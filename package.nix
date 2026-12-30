{
  pkgs,
  lib,
  pinned ? { },
  revision ? "dirty",
}:

let
  lock = builtins.fromJSON (builtins.readFile ./flake.lock);
  source =
    name:
    let
      inherit (lock.nodes.${name}.locked) url narHash;
    in
    builtins.fetchTarball {
      inherit url;
      sha256 = narHash;
    };
  compiler = pinned.compiler or (pkgs.callPackage (source "lyren" + "/package.nix") { });
  blood-src = pinned.blood-src or (source "blood-src");
  bcow-src = pinned.bcow-src or (source "bcow-src");

  files = path: extensions: lib.fileset.fileFilter (file: lib.any file.hasExt extensions) path;
  sources = lib.fileset.toSource {
    root = ./.;
    fileset = lib.fileset.unions [
      ./README.md
      ./BENCHMARKS.md
      ./flake.lock
      ./flake.nix
      ./package.nix
      ./nix/blacksmith.nix
      ./.github/actionlint.yaml
      ./.github/repository.json
      (files ./scripts [ "py" ])
      ./vendor/blood
      ./vendor/bcow
      (files ./.github/workflows [ "yml" ])
      (files ./apps [
        "lyr"
        "md"
      ])
      (files ./bench [
        "py"
        "json"
        "sh"
      ])
      (files ./pages [
        "py"
        "html"
      ])
      (files ./tests [ "py" ])
    ];
  };

  darwin = pkgs.stdenv.hostPlatform.isDarwin;
  version = (builtins.fromJSON (builtins.readFile ./bench/toolchain.json)).blood_compiler;
  platform = if darwin then "macos-arm64" else "linux-x86_64";
  archive = pkgs.fetchurl {
    url = "https://github.com/anomalyco/blood/releases/download/v${version}/blood-${version}-${platform}.tar.gz";
    sha256 =
      if darwin then
        "d057a989731a975d68da322a5cee546b72dff5a0553ae9a7df0bf3cdbe2bf028"
      else
        "48d8559540831112ae35d5699db990eec5176566eee8e3ac29505fd34e62c1e6";
  };
  blood =
    pkgs.runCommand "blood-${version}"
      {
        nativeBuildInputs = lib.optionals (!darwin) [ pkgs.autoPatchelfHook ];
        buildInputs = lib.optionals (!darwin) [ pkgs.stdenv.cc.cc.lib ];
        dontStrip = true;
      }
      ''
        mkdir -p "$out"
        tar -xzf ${archive} -C "$out"
        test -x "$out/blood"
        ${lib.optionalString (!darwin) ''autoPatchelf -- "$out"''}
      '';
  linker = pkgs.runCommand "blood-linker" { } ''
    mkdir -p "$out/bin"
    ln -s ${pkgs.lld}/bin/ld.lld "$out/bin/ld.lld-18"
  '';
  rivals = lib.makeBinPath (
    with pkgs;
    [
      coreutils
      diffutils
      gnused
      gawk
      fd
      ripgrep
      jq
      b3sum
    ]
  );
  toolchain =
    if darwin then
      "/usr/bin:/bin:/usr/sbin:/sbin"
    else
      lib.makeBinPath [
        pkgs.clang
        pkgs.binutils
        linker
        pkgs.coreutils
      ];
  command =
    mode:
    pkgs.writeShellScriptBin "lyren-apps-${mode}" ''
      set -eu
      unset SDKROOT DEVELOPER_DIR
      export PATH=${toolchain}
      export LYREN_APPS_GIT=${pkgs.gitMinimal}/bin/git
      export LYREN_APPS_REV=${lib.escapeShellArg revision}
      export LYREN_APPS_RIVALS=${rivals}
      export BLOOD_SOURCE=${blood-src}
      export BLOOD=${blood}/blood
      ${lib.optionalString (!darwin) ''
        export BLOOD_LIBLLVM=${lib.getLib pkgs.llvmPackages_20.llvm}/lib/libLLVM.so
        test -f "$BLOOD_LIBLLVM"
      ''}
      export LYR=${compiler}/bin/lyr
      exec ${pkgs.python3}/bin/python3 -B -E -s ${sources}/bench/cli.py ${mode} "$@"
    '';
in
(command "verify").overrideAttrs (previous: {
  passthru = (previous.passthru or { }) // {
    inherit compiler blood;
    blacksmith = pkgs.callPackage ./nix/blacksmith.nix { };
    build = command "build";
    bench = command "bench";
    check = pkgs.writeShellScriptBin "lyren-apps-check" ''
      set -eu
      export PATH=${
        lib.makeBinPath [
          pkgs.gitMinimal
          pkgs.bash
          pkgs.coreutils
        ]
      }
      cd ${sources}
      BLOOD_SOURCE=${blood-src} BCOW_SOURCE=${bcow-src} ${pkgs.python3}/bin/python3 -B -E -s bench/build.py
      ${pkgs.ruff}/bin/ruff check --no-cache bench tests pages scripts
      ${pkgs.ruff}/bin/ruff format --no-cache --check bench tests pages scripts
      ${pkgs.nixfmt}/bin/nixfmt --check flake.nix package.nix nix/blacksmith.nix
      ${pkgs.typos}/bin/typos README.md BENCHMARKS.md flake.nix package.nix nix .github apps bench tests pages scripts
      ${pkgs.actionlint}/bin/actionlint -config-file .github/actionlint.yaml .github/workflows/*.yml
      ${pkgs.python3}/bin/python3 -B -E -s scripts/test_repository.py
      exec ${pkgs.python3}/bin/python3 -B -E -s bench/test_bench.py
    '';
    render = pkgs.writeShellScriptBin "lyren-apps-render" ''
      exec ${pkgs.python3}/bin/python3 -B -E -s ${sources}/bench/render.py "$@"
    '';
  };
})
