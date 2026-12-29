package android.content.pm;
import android.os.UserHandle;
/** AOSP stub of Samsung's SemUserInfo: a plain user with no special flags. */
public class SemUserInfo {
    public int id;
    public SemUserInfo(int id) { this.id = id; }
    public UserHandle getUserHandle() { return UserHandle.getUserHandleForUid(id * 100000); }
    public boolean hasFlags(int flags) { return false; }
    public int getId() { return id; }
}
