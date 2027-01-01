{
  description = "Native Lyren apps and the Blood CLI workloads";

  inputs.lyren.url = "tarball+https://github.com/lyren-lang/lyren/archive/229d2692f7005b3bbd453af4acbb333d38dd3b00b40281dea75fac71cefe5b4f.tar.gz";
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
