{
  description = "Native Lyren apps and the Blood CLI workloads";

  inputs.lyren.url = "tarball+https://github.com/ubugeeei-prod/lyren/archive/387e60518814f45993b97c99abf2e820c66d331cf98750c2ad27d7a998554801.tar.gz";
  inputs.blood-src = {
    url = "tarball+https://codeload.github.com/anomalyco/blood/tar.gz/3f40e349e167a8a4a0abe419c70c60bb938cefe0";
    flake = false;
  };

  inputs.bcow-src = {
    url = "tarball+https://codeload.github.com/vilmerfrost/bcow/tar.gz/aa6dc9384a54d14578baeac2a9197cfb1d3430e1";
    flake = false;
  };

  outputs =
    {
      self,
      lyren,
      blood-src,
      bcow-src,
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
              inherit blood-src bcow-src;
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
