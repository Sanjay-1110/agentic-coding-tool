import argparse
import os
import sys
import json
from openai import OpenAI



API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    tools_array = [{
            "type": "function",
            "function":{
                "name":"Read",
                "description":"Read and return the contents of the file",
                "parameters":{
                    "type":"object",
                    "properties":{
                        "file_path":{
                        "type": "string",
                        "description": "Path for file to be read"
                    }
                    },
                    "required":["file_path"]
                }
            }
        },]
    
    messages_array = [{"role": "user", "content": args.p}]

    while True:
        tool_req = True
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages = messages_array,
            tools=tools_array if tool_req else []
        )

        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")

        # You can use print statements as follows for debugging, they'll be visible when running tests.
        print("Logs from your program will appear here!", file=sys.stderr)

        messages_array.append(chat.choices[0].message)
        tools_call = chat.choices[0].message.tool_calls
        if tools_call is None:
            print(messages_array[-1].content)
            return 0
        else:
            tools_call_obj = chat.choices[0].message.tool_calls[0]
            content,flag = call_them_tools(tools_call_obj.function.name, tools_call_obj.function.arguments)
            tool_call_result = {}
            if flag == 0:
                tool_call_result = {
                    "role":"tool",
                    "tool_call_id":tools_call_obj.id,
                    "content":content
                }
               
            elif flag == 1:
                tool_call_result = {
                    "role":"tool",
                    "tool_call_id":tools_call_obj.id,
                    "content":"File Not Found"
                }
            else:
                tool_call_result = {
                    "role":"tool",
                    "tool_call_id":tools_call_obj.id,
                    "content":"An unkown error occured"
                }
            messages_array.append(tool_call_result)

def call_them_tools(name, args):
    fname = name.lower()
    argument = json.loads(args)['file_path']
    if(fname == 'read'):
       return read_file(argument)


def read_file(arg):
    file_path = arg
    content = ""
    flag = -1
    try:
        with open(file_path,'r',encoding='utf-8') as file:
            content = file.read()
            flag = 0
    except FileNotFoundError:
        flag = 1
    except Exception:
        pass

    return(content,flag)



if __name__ == "__main__":
    main()
