import json
from src.json_text import json_text

def conversation_context(record_id):
    '''Extract context from the dataset'''
    record = {}
    pretext = ''
    posttext = ''
    with open("../data/convfinqa_dataset.json", "r") as f:
        dataset = json.load(f)
    for split in dataset:
        for recordList in dataset[split]:
            if recordList["id"] == record_id:
                record = recordList
                pretext = record["doc"]["pre_text"]
                posttext = record["doc"]["post_text"]
                tableData = json_text(record["doc"]["table"])
                return f"{pretext}\n\ntableData: {tableData}\n\n{posttext}"
    if not record:
        print(f"Record with id {record_id} not found.")
    
