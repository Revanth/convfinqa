def json_text(tableData):
    text = ""
    for title, data in tableData.items():
        text += f"\n{title}\n"
        for key, value in data.items():
            text += f"{key}: {value}\n"
    return text

