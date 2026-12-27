"""Connection verification without dumping private decision values."""
from .runtime import Runtime
import json
import sys

def main():
    try:
        runtime = Runtime.from_env()
        data = runtime.context()
        print(json.dumps({"project":runtime.project,"revision":data["revision"],"object_count":len(data["objects"])}))
        return 0
    except Exception:
        print("Symbrel verification failed. Check project and private runtime connection.",file=sys.stderr)
        return 1
if __name__ == "__main__":
    sys.exit(main())
