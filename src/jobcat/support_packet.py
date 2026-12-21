"""Generate a minimal support packet without reading any career data."""
import argparse
import json
from uuid import uuid4

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("category", choices=("technical", "feedback"))
    args = parser.parse_args(argv)
    print(json.dumps({"version":1,"project":"jobcat","id":str(uuid4()),"category":args.category}))

if __name__ == "__main__":
    main()
