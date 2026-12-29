{
  description = "Native Lyren apps and the Blood CLI workloads";

  inputs.lyren.url = "tarball+https://github.com/ubugeeei-prod/lyren/archive/253c93bf5e5c297be982173f412870134d665a3b4a5ea77c7c8265fc58bde07e.tar.gz";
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
          verify = pkgs.callPackage ./package.nix {
            revision = self.rev or "dirty";
            pinned = {
              compiler = lyren.packages.${system}.lyren;
              inherit blood-src;
            };
          };
        in
        {
          inherit verify;
          inherit (verify)
            compiler
            blood
            blacksmith
            build
            bench
            check
            render
            ;
          default = verify;
        }
      );
    };
}
