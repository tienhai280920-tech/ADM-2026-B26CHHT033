package adm.fs;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import org.apache.hadoop.fs.FileStatus;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.fs.RawLocalFileSystem;
import org.apache.hadoop.fs.permission.FsPermission;

/**
 * ADM Lab (Windows): RawLocalFileSystem khong goi winutils.exe.
 * Hadoop tren Windows dung winutils.exe de doi quyen/doc quyen file; may local khong can buoc nay.
 * Lop nay bo qua thao tac quyen (setPermission/setOwner) va tra ve FileStatus voi quyen mac dinh,
 * moi thao tac doc/ghi/doi ten/xoa van dung java.io.File cua RawLocalFileSystem.
 */
public class WinRawLocalFileSystem extends RawLocalFileSystem {

  @Override
  public void setPermission(Path p, FsPermission permission) throws IOException {
    // bo qua: khong can quyen POSIX tren Windows local
  }

  @Override
  public void setOwner(Path p, String username, String groupname) throws IOException {
    // bo qua
  }

  @Override
  public FileStatus getFileStatus(Path f) throws IOException {
    File file = pathToFile(f);
    if (!file.exists()) {
      throw new FileNotFoundException("File " + f + " does not exist");
    }
    boolean dir = file.isDirectory();
    return new FileStatus(dir ? 0L : file.length(), dir, 1, getDefaultBlockSize(f),
        file.lastModified(), 0L,
        dir ? FsPermission.getDirDefault() : FsPermission.getFileDefault(),
        "", "", makeQualified(f));
  }

  @Override
  public FileStatus getFileLinkStatus(Path f) throws IOException {
    return getFileStatus(f);
  }

  @Override
  public FileStatus[] listStatus(Path f) throws IOException {
    File file = pathToFile(f);
    if (!file.exists()) {
      throw new FileNotFoundException("File " + f + " does not exist");
    }
    if (!file.isDirectory()) {
      return new FileStatus[] {getFileStatus(f)};
    }
    String[] names = file.list();
    List<FileStatus> out = new ArrayList<>();
    if (names != null) {
      for (String n : names) {
        try {
          out.add(getFileStatus(new Path(f, n)));
        } catch (FileNotFoundException e) {
          // file bi xoa trong luc liet ke: bo qua
        }
      }
    }
    return out.toArray(new FileStatus[0]);
  }
}
