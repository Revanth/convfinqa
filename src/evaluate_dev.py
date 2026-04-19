import json
from src.conversation_agent import run_conversation_agent
import random

def evaluate_dev():
    """Evaluation function for ConvFinQA"""
    with open("../data/convfinqa_dataset.json", "r") as f:
        dataset = json.load(f)
    turn_stats = {
        f"turn_{i+1}": {"correct": 0, "total": 0}
        for i in range(10)  # Assuming a maximum of 6 turns per conversation
    }
    sample = random.sample(dataset["dev"], 200)  # Just evaluate on a random sample of 1 example for now
    for split in sample:
        record_id = split["id"]
        question = split["dialogue"]["conv_questions"]
        answer = split["dialogue"]["executed_answers"]
        history = []
        print(f"Record ID: {record_id}")
        print("-" * 50)
        for index, (model_question, model_answer) in enumerate(zip(question, answer)):
            print(f"Model Question: {model_question}")
            response = run_conversation_agent(record_id, model_question, history)
            history.append({"role": "user", "content": model_question})
            history.append({"role": "assistant", "content": response})
            print(f"Response: {response}")
            print(f"Model Answer: {model_answer}")
            try:
                response_string = str(response).strip().lower()
                model_answer_string = str(model_answer).strip().lower()
                if response_string == model_answer_string:
                    turn_stats[f"turn_{index+1}"]["correct"] += 1
                else:
                    response_value = float(response)
                    model_answer_value = float(model_answer)
                    if response_value == model_answer_value:
                        turn_stats[f"turn_{index+1}"]["correct"] += 1
                    elif model_answer_value != 0.0 and abs(response_value - model_answer_value) / abs(model_answer_value) <= 0.01:
                        turn_stats[f"turn_{index+1}"]["correct"] += 1
            except:
                pass
            turn_stats[f"turn_{index+1}"]["total"] += 1
        print("=" * 50)
    print("Turn-wise Accuracy:")
    for turn, stats in turn_stats.items():
        accuracy = stats["correct"] / stats["total"] if stats["total"] > 0 else 0
        print(f"{turn}: {accuracy:.2%} ({stats['correct']}/{stats['total']})")