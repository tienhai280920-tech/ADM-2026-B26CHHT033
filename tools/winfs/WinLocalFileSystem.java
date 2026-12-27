package adm.fs;

import org.apache.hadoop.fs.LocalFileSystem;

/** LocalFileSystem (co checksum) dung WinRawLocalFileSystem ben duoi. Dang ky qua fs.file.impl. */
public class WinLocalFileSystem extends LocalFileSystem {
  public WinLocalFileSystem() {
    super(new WinRawLocalFileSystem());
  }
}
