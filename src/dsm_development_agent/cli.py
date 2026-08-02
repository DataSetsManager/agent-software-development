import argparse,json
from .worker import run_once
def main():
    parser=argparse.ArgumentParser(prog="dsm-development-agent"); parser.add_argument("--once",action="store_true",required=True); parser.parse_args(); print(json.dumps(run_once(),ensure_ascii=False)); return 0
if __name__=="__main__": raise SystemExit(main())
