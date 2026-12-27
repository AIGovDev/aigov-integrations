"""Standard-library integrity tests; no actual integration code."""
import gzip, io, json, pathlib, tarfile, tempfile, unittest
import integration_integrity as guard
class IntegrityTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=pathlib.Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def archive(self, files, extra=()):
        with tarfile.open(self.root/"sample.tar.gz","w:gz") as t:
            for name,data in files.items():
                m=tarfile.TarInfo(name);m.size=len(data);t.addfile(m,io.BytesIO(data))
            for obj in extra:t.addfile(obj)
        return "sample.tar.gz"
    def good(self, files=None):
        data={"LICENSE":b"license","sample.py":b"raise RuntimeError('must never execute')"}
        if files is not None:data.update(files)
        data["MANIFEST.sha256"]="".join(f"{guard.sha(v)}  {k}\n" for k,v in data.items()).encode()
        return data
    def test_valid_archive_and_never_execute_code(self):
        self.assertEqual(guard.archive_check(self.root,self.archive(self.good())),(3,2,True))
    def test_tar_traversal(self):
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good({"../escape":b"x"})))
    def test_tar_absolute(self):
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good({"/escape":b"x"})))
    def test_tar_backslash(self):
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good({"bad\\x":b"x"})))
    def test_tar_symlink(self):
        x=tarfile.TarInfo("link");x.type=tarfile.SYMTYPE;x.linkname="../secret"
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good(),[x]))
    def test_tar_hardlink(self):
        x=tarfile.TarInfo("link");x.type=tarfile.LNKTYPE;x.linkname="sample.py"
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good(),[x]))
    def test_tar_device(self):
        x=tarfile.TarInfo("node");x.type=tarfile.CHRTYPE
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good(),[x]))
    def test_tar_duplicate_folded(self):
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good({"./sample.py":b"new"})))
    def test_tar_file_dir_collision(self):
        with self.assertRaises(ValueError):guard.archive_check(self.root,self.archive(self.good({"sample.py/child":b"new"})))
    def test_tar_checksum_tamper(self):
        files=self.good();files["sample.py"]=b"tamper"
        with self.assertRaisesRegex(ValueError,"checksum"):guard.archive_check(self.root,self.archive(files))
    def test_tar_manifest_missing_entry(self):
        files=self.good();files["unlisted"]=b"tamper"
        with self.assertRaisesRegex(ValueError,"coverage"):guard.archive_check(self.root,self.archive(files))
    def test_tar_oversized(self):
        with self.assertRaisesRegex(ValueError,"member size limit"):guard.archive_check(self.root,self.archive(self.good({"big":b"x"*(guard.MAX_MEMBER+1)})))
    def test_tar_member_count(self):
        with self.assertRaisesRegex(ValueError,"count limit"):guard.archive_check(self.root,self.archive(self.good({str(i):b"x" for i in range(guard.MAX_MEMBERS+1)})))
    def test_tar_expansion_limit(self):
        with self.assertRaisesRegex(ValueError,"expansion limit"):guard.archive_check(self.root,self.archive(self.good({str(i):b"x"*1_000_000 for i in range(9)})))
    def test_tar_trailing_gzip_bomb(self):
        p=self.root/self.archive(self.good())
        with p.open("ab") as f:f.write(gzip.compress(b"x"*(guard.MAX_EXPANDED+1)))
        with self.assertRaisesRegex(ValueError,"expansion limit"):guard.archive_check(self.root,p.name)
    def test_missing_license_known_blocker(self):
        files={"sample.py":b"a"};files["MANIFEST.sha256"]=(guard.sha(b"a")+"  sample.py\n").encode()
        p=self.archive(files)
        with self.assertRaisesRegex(ValueError,"license"):guard.archive_check(self.root,p)
        self.assertEqual(guard.archive_check(self.root,p,missing_license=True),(2,1,False))
    def test_symlink_repository_file(self):
        (self.root/"real").write_bytes(b"abc");(self.root/"link").symlink_to("real")
        with self.assertRaisesRegex(ValueError,"symlink"):guard.read_file(self.root,"link")
    def test_symlink_repository_directory(self):
        (self.root/"real").mkdir(); (self.root/"real"/"file").write_bytes(b"abc");(self.root/"link").symlink_to("real")
        with self.assertRaisesRegex(ValueError,"symlink"):guard.read_file(self.root,"link/file")
    def test_rendered_pending_snapshot(self):
        base=pathlib.Path(__file__).parent
        data=json.loads((base/"pending-integrations.json").read_text())
        self.assertEqual(len(data["entries"]),13)
        self.assertEqual(guard.validate_metadata(data),sum(len(r["files"]) for r in data["entries"]))
        self.assertEqual(guard.render(data),(base/"PENDING-INTEGRATIONS.md").read_text())
    def test_metadata_rejects_production_claim(self):
        data=json.loads((pathlib.Path(__file__).parent/"pending-integrations.json").read_text())
        data["entries"][0]["production_tested"]=True
        with self.assertRaisesRegex(ValueError,"claim"):guard.validate_metadata(data)
    def test_metadata_rejects_invalid_merge_pin(self):
        data=json.loads((pathlib.Path(__file__).parent/"pending-integrations.json").read_text())
        data["entries"][0]["merge_commit_sha"]=None
        with self.assertRaisesRegex(ValueError,"merge pin"):guard.validate_metadata(data)
    def test_metadata_rejects_duplicate_file(self):
        data=json.loads((pathlib.Path(__file__).parent/"pending-integrations.json").read_text())
        data["entries"][1]["files"].append(data["entries"][0]["files"][0])
        with self.assertRaisesRegex(ValueError,"duplicate"):guard.validate_metadata(data)
if __name__=="__main__":unittest.main()
