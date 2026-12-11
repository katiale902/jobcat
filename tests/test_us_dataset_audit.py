import csv
import importlib.util
from pathlib import Path

spec=importlib.util.spec_from_file_location("audit_us_dataset",Path(__file__).resolve().parents[1]/"scripts/audit_us_dataset.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

def test_audit_us_dataset(tmp_path):
    path=tmp_path/"sample.csv"
    with path.open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow([*module.FIELDS,"location","fraudulent"])
        for text,loc,label in [("one","US, NY","1"),("ONE","US, CA","1"),("two","US","0"),("three","CA","0"),("four","","1"),("five","US","0"),("five","US","1")]:
            w.writerow([text,"","","","",loc,label])
    result=module.audit(path)
    assert result["rows"]==7
    assert result["outside_or_unknown_scope"]==2
    assert result["unique_fraud"]==1
    assert result["unique_legitimate"]==1
    assert result["exact_duplicate_rows"]==2
    assert result["conflicting_label_groups"]==1
