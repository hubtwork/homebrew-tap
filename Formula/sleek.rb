class Sleek < Formula
  desc "Shared repository workflows for coding agents"
  homepage "https://github.com/hubtwork/Sleek"
  version "0.2.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.2.0/sleek-v0.2.0-aarch64-apple-darwin.tar.gz"
      sha256 "f545ac10bc9db31354ea0a8a747ebf7ded5a802b141c7c872baa4631033165a8"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.2.0/sleek-v0.2.0-x86_64-apple-darwin.tar.gz"
      sha256 "08bd4829d53c9ab66f0fe8adecbedf121b48078db746719469cb21119b985fdb"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.2.0/sleek-v0.2.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "25c26cceee35575de938d08ae2d4e45250c0124f806d167367bfdf090092416c"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.2.0/sleek-v0.2.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "8ce483eedb8521ab6404b6adbe0e4a30f89870ab155721ba1d773294fd69c643"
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
