class Sleek < Formula
  desc "Shared repository workflows for coding agents"
  homepage "https://github.com/hubtwork/Sleek"
  version "0.4.0"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.4.0/sleek-v0.4.0-aarch64-apple-darwin.tar.gz"
      sha256 "d0b0f4271ab3cf56eaf1272baf3d2d6225dc3fc8ee9c46db639f3e640cce91d8"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.4.0/sleek-v0.4.0-x86_64-apple-darwin.tar.gz"
      sha256 "2de00aa57d6500017f26b93e2bfdec7b052bca0a13777230befe2e6a100d9f60"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.4.0/sleek-v0.4.0-aarch64-unknown-linux-gnu.tar.gz"
      sha256 "f4d9b183ef581807523c9f4dba18e55df8fc1ee78a3cf650a5db11569c164592"
    end

    on_intel do
      url "https://github.com/hubtwork/Sleek/releases/download/v0.4.0/sleek-v0.4.0-x86_64-unknown-linux-gnu.tar.gz"
      sha256 "c8a0b987b96c0e3e1e7705587792cd0cfd2a272ee110824176df77f986eb795b"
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
