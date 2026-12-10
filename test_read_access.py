import tempfile
import unittest
from pathlib import Path
import read_access as access


class ReadAccessTests(unittest.TestCase):
    def test_default_and_strict(self):
        self.assertEqual(access.external_rules(access.normalize({})), [('external_directory', '*', 'ask')])
        self.assertEqual(access.external_rules(access.normalize({'external_read':'deny'})), [('external_directory', '*', 'deny')])

    def test_explicit_paths_and_shared(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve().as_posix()
            profile = access.normalize({'read_paths':[path,path]})
            self.assertEqual(profile['read_paths'], [path])
            self.assertEqual(access.external_rules(profile,[path]), [('external_directory','*','ask'),('external_directory',path,'allow'),('external_directory',path+'/*','allow')])

    def test_reject_unsafe_configuration(self):
        for data in [{'external_read':'allow'}, {'read_paths':['relative']}, {'read_paths':'bad'}, {'read_paths':[str(Path.home())]}, {'read_paths':[str(Path.home().anchor)]}, {'other':True}]:
            with self.subTest(data=data), self.assertRaises((ValueError,OSError)):
                access.normalize(data)

    def test_no_write_grants(self):
        self.assertTrue(all(action=='read' and effect=='deny' for action,_,effect in access.secret_rules()))
        self.assertTrue(all(action=='external_directory' for action,_,_ in access.external_rules(access.normalize({}))))


if __name__=='__main__': unittest.main()
