class Sleek < Formula
  desc "Shared repository workflows for coding agents"
  homepage "https://github.com/hubtwork/Sleek"
  version "0.3.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.3.0/sleek-v0.3.0-aarch64-apple-darwin.tar.gz"
      sha256 "a12495f1a510a44279b1111b5f0ba44ed3cf4c6b8fb38d7d08db862aae727f6e"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.3.0/sleek-v0.3.0-x86_64-apple-darwin.tar.gz"
      sha256 "0d4894ce8587084b35c2bdd99c320e5d9cc27de59644cbfab6f3e247ca88c2b8"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.3.0/sleek-v0.3.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "f5e2bfa1ecf5bc06be24d3df9446e7a639b1a8a5bed9b747483194c322ab1da9"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.3.0/sleek-v0.3.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "4818be3d504cde2d8e12548a5f02cbe69d757bc3bcdfdba706ee3fbc7282ff71"
    end
  end

  def install
    bin.install "sleek"
    pkgshare.install "LICENSE"
  end

  def caveats
    <<~EOS
      Run sleek setup --dry-run to preview setup.
      Run sleek setup --apply to initialize ~/.sleek and attach selected agents.
    EOS
  end

  test do
    assert_equal "sleek #{version}", shell_output("#{bin}/sleek --version").strip
    assert_predicate pkgshare/"LICENSE", :file?
    ENV["SLEEK_HOME"] = (testpath/".sleek").to_s
    shell_output("#{bin}/sleek setup --dry-run")
    refute (testpath/".sleek").exist?
  end
end
