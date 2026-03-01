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

    chat = client.chat.completions.create(
         model="anthropic/claude-haiku-4.5",
        messages=[{"role": "user", "content": args.p}],
        tools=[{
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
        }]
    )

    if not chat.choices or len(chat.choices) == 0:
        raise RuntimeError("no choices in response")

    # You can use print statements as follows for debugging, they'll be visible when running tests.
    print("Logs from your program will appear here!", file=sys.stderr)

    tools_call = chat.choices[0].message.tool_calls
    if tools_call is None:
        print(chat.choices[0].message.content)
        return 0
    else:
        tools_call_obj = chat.choices[0].message.tool_calls[0]
        content,flag = call_them_tools(tools_call_obj.function.name, tools_call_obj.function.arguments)

        if flag == 0:
            # chat = client.chat.completions.create(
            
            #     model="anthropic/claude-haiku-4.5",
            #     messages=[{"role": "user", "content": args.p},{"role": "user", "content":content}],
            #     tools=[{
            #         "type": "function",
            #         "function":{
            #             "name":"Read",
            #             "description":"Read and return the contents of the file",
            #             "parameters":{
            #                 "type":"object",
            #                 "properties":{
            #                     "file_path":{
            #                     "type": "string",
            #                     "description": "Path for file to be read"
            #                 }
            #                 },
            #                 "required":["file_path"]
            #             }
            #         }
            #     }]
            # )

            # print(chat.choices[0].message.content)
            print(content)
        elif flag == 1:
            print("File is not found")
        else:
            print("An error occured")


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
