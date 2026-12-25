"""python3 example.py SEED FOLDER   writes input.json and truth.json of a practice instance
python3 example.py --score FOLDER   scores FOLDER/answer.json against FOLDER/truth.json"""
import json, os, sys
import task

if sys.argv[1] == "--score":
    load = lambda n: json.load(open(os.path.join(sys.argv[2], n)))
    print(task.score(load("answer.json"), load("truth.json")))
else:
    public, truth = task.make(int(sys.argv[1]))
    os.makedirs(sys.argv[2], exist_ok=True)
    for name, doc in (("input.json", public), ("truth.json", truth)):
        with open(os.path.join(sys.argv[2], name), "w") as f:
            json.dump(doc, f)
