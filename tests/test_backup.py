import os,sqlite3,tempfile,time,unittest
from pathlib import Path
from scripts.backup_sqlite import backup
class Backup(unittest.TestCase):
    def test_backup_integrity_and_retention(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);db=p/"source.sqlite3";out=p/"backups";out.mkdir()
            with sqlite3.connect(db) as c:
                c.execute("PRAGMA journal_mode=WAL");c.execute("CREATE TABLE users(id INTEGER)");c.execute("INSERT INTO users VALUES(1)")
            old=out/"bible-auto-old.sqlite3";old.write_text("old")
            keep=out/"bible-before-release-old.sqlite3";keep.write_text("keep")
            ts=time.time()-40*86400
            os.utime(old,(ts,ts));os.utime(keep,(ts,ts))
            saved=backup(db,out)
            with sqlite3.connect(saved) as c:
                self.assertEqual(c.execute("SELECT * FROM users").fetchall(),[(1,)])
                self.assertEqual(c.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertFalse(old.exists());self.assertTrue(keep.exists())
            self.assertEqual(saved.stat().st_mode&0o777,0o600)
