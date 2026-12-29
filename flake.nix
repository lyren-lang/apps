{
  description = "Native Lyren apps and the Blood CLI workloads";

  inputs.lyren.url = "tarball+https://github.com/ubugeeei-prod/lyren/archive/217ba34ef69da9c1401e5240eb6f1d03f53a91e0a057ee88e3b7b014afabb28a.tar.gz";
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
