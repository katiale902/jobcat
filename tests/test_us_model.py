import importlib.util
import sys
from pathlib import Path

scripts=Path(__file__).resolve().parents[1]/"scripts"
sys.path.insert(0,str(scripts))
try:
    spec=importlib.util.spec_from_file_location("train_us_model",scripts/"train_us_model.py")
    ml=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ml)
finally:
    sys.path.remove(str(scripts))

def test_train_deterministic_and_contact_redaction():
    rows=[("paid training fraud fee",1,"a")]*3+[("engineering salary benefits",0,"b")]*3
    model=ml.train(rows)
    assert model==ml.train(list(reversed(rows)))
    assert ml.score(model,"fraud fee")>ml.score(model,"engineering benefits")
    assert "example" not in ml.tokens("contact person@example.com or https://example.com/jobs")
    assert ml.metrics([1,0,1,0],[True,True,False,False])["f1"]==0.5

def test_group_split_disjoint():
    rows=[("synthetic",label,"group"+str(i)) for i in range(100) for label in (0,1)]
    folds=ml.split(rows)
    groups=[{r[2] for r in fold} for fold in folds.values()]
    assert all(not a&b for i,a in enumerate(groups) for b in groups[i+1:])
    assert ml.split(rows)==folds
