class Sleek < Formula
  desc "Shared repository workflows for coding agents"
  homepage "https://github.com/hubtwork/Sleek"
  version "0.1.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.1.0/sleek-v0.1.0-aarch64-apple-darwin.tar.gz"
      sha256 "9965926c19cf43e009fa05a67ac0f1c49e5fa5bb7de54b4a3cdc180755e27b36"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.1.0/sleek-v0.1.0-x86_64-apple-darwin.tar.gz"
      sha256 "9dcb7e767d673a6c75b40c86ff771076a68055885dcc1267bd93d3c456d28e49"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.1.0/sleek-v0.1.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "fe99971a4cc7ab2ebdf3954c9167f8e9efc19daa9628a57d17f84cda58b90786"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.1.0/sleek-v0.1.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "bb7405edb6e92f68105219b05f2dfbec9da16162b80e88fe59766aa3ac9e611f"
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
