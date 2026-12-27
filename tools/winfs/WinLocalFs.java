package adm.fs;

import java.io.IOException;
import java.net.URI;
import java.net.URISyntaxException;
import org.apache.hadoop.conf.Configuration;
import org.apache.hadoop.fs.DelegateToFileSystem;

/** AbstractFileSystem cho FileContext API (fs.AbstractFileSystem.file.impl). */
public class WinLocalFs extends DelegateToFileSystem {
  public WinLocalFs(URI uri, Configuration conf) throws IOException, URISyntaxException {
    super(uri, new WinRawLocalFileSystem(), conf, "file", false);
  }
}
