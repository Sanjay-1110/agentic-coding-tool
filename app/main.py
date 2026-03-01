import argparse
import os
import sys
import json
from openai import OpenAI
import subprocess as sp




API_KEY = os.getenv("OPENROUTER_API_KEY")
BASE_URL = os.getenv("OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")


def main():
    MAX_ITERATIONS = 20
    itr = 0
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
        },
        {
            "type": "function",
            "function": {
                "name": "Write",
                "description": "Write content to a file",
                "parameters": {
                "type": "object",
                "required": ["file_path", "content"],
                "properties": {
                    "file_path": {
                    "type": "string",
                    "description": "The path of the file to write to"
                    },
                    "content": {
                    "type": "string",
                    "description": "The content to write to the file"
                    }
                }
                }
            }
        },
        {
            "type": "function",
            "function": {
                "name": "Bash",
                "description": "Execute a shell command",
                "parameters": {
                "type": "object",
                "required": ["command"],
                "properties": {
                    "command": {
                    "type": "string",
                    "description": "The command to execute"
                    }
                }
                }
            }
        }
    ]
    
    messages_array = [{"role": "user", "content": args.p}]

    while itr < MAX_ITERATIONS:
        chat = client.chat.completions.create(
            model="anthropic/claude-haiku-4.5",
            messages = messages_array,
            tools=tools_array
        )

        if not chat.choices or len(chat.choices) == 0:
            raise RuntimeError("no choices in response")

    
        print("Logs from your program will appear here!", file=sys.stderr)

        messages_array.append(chat.choices[0].message)

        tools_call = chat.choices[0].message.tool_calls

        if tools_call is None:
            print(messages_array[-1].content)
            return 0
        else:
            tools_call_obj = chat.choices[0].message.tool_calls[0]
            result = call_them_tools(tools_call_obj.function.name, tools_call_obj.function.arguments)
        
            tool_call_result = {
                "role":"tool",
                "tool_call_id":tools_call_obj.id,
                "content":result
            }
               
            messages_array.append(tool_call_result)
        itr+=1



def call_them_tools(name, arguments):
    tool_name = name.lower()
    args = json.loads(arguments)
    
    
    if(tool_name == 'read'):
       file_path = args['file_path']

       return read_file(file_path)
    
    if(tool_name == 'write'):
        file_path = args['file_path']
        content = args['content']

        return write_file(file_path,content)
    
    if(tool_name == 'bash'):
        command = args['command']

        return exec_bash(command)
    return f"Unknown Tool: {tool_name}"


def read_file(file_path):
    try:
        with open(file_path,'r',encoding='utf-8') as file:
            content = file.read()
    except FileNotFoundError:
        content = "File Not Found"
    except Exception:
        content = "Some error occured"

    return content


def write_file(file_path, content):
    try:
        with open(file_path, 'w' , encoding='utf-8') as file:
            file.write(content)
            content = "File written Successfully"
    except Exception:
        content = "Some error occured"

    return content


def exec_bash(command):
    try:
        result = sp.run(command,capture_output=True, shell=True, text=True)
        content = result.stdout or result.stderr
    except Exception as e:
        content = f"Command Failed: {e}"

    return content




if __name__ == "__main__":
    main()
