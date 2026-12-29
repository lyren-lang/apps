{
  description = "Native Lyren apps and the Blood CLI workloads";

  inputs.lyren.url = "tarball+https://github.com/ubugeeei-prod/lyren/archive/c11f6e1cae1c57f8cb833f89d39d24429750c0d5dc7c5d6bbff53dedf7c0ceaa.tar.gz";
  inputs.blood-src = {
    url = "tarball+https://codeload.github.com/anomalyco/blood/tar.gz/3f40e349e167a8a4a0abe419c70c60bb938cefe0";
    flake = false;
  };

  outputs =
    {
      self,
      lyren,
      blood-src,
      ...
    }:
    let
      inherit (lyren.inputs.nixpkgs) lib;
      eachSystem = lib.genAttrs [
        "aarch64-darwin"
        "x86_64-linux"
      ];
    in
    {
      packages = eachSystem (
        system:
        let
          pkgs = lyren.inputs.nixpkgs.legacyPackages.${system};
          darwin = pkgs.stdenv.hostPlatform.isDarwin;
          compiler = lyren.packages.${system}.lyren;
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
              export LYREN_APPS_REV=${self.rev or "dirty"}
              export LYREN_APPS_RIVALS=${rivals}
              export BLOOD_SOURCE=${blood-src}
              export BLOOD=${blood}/blood
              ${lib.optionalString (!darwin) ''
                export BLOOD_LIBLLVM=${lib.getLib pkgs.llvmPackages_20.llvm}/lib/libLLVM.so
                test -f "$BLOOD_LIBLLVM"
              ''}
              export LYR=${compiler}/bin/lyr
              exec ${pkgs.python3}/bin/python3 -B -E -s ${self}/bench/cli.py ${mode} "$@"
            '';
        in
        {
          inherit compiler blood;
          build = command "build";
          verify = command "verify";
          bench = command "bench";
          default = command "verify";
          check = pkgs.writeShellScriptBin "lyren-apps-check" ''
            set -eu
            cd ${self}
            ${pkgs.ruff}/bin/ruff check --no-cache bench tests
            ${pkgs.ruff}/bin/ruff format --no-cache --check bench tests
            ${pkgs.nixfmt}/bin/nixfmt --check flake.nix
            ${pkgs.typos}/bin/typos README.md flake.nix .github/workflows apps bench tests
            ${pkgs.actionlint}/bin/actionlint .github/workflows/bench.yml
            exec ${pkgs.python3}/bin/python3 -B -E -s bench/test_bench.py
          '';
          render = pkgs.writeShellScriptBin "lyren-apps-render" ''
            exec ${pkgs.python3}/bin/python3 -B -E -s ${self}/bench/render.py "$@"
          '';
        }
      );
    };
}
