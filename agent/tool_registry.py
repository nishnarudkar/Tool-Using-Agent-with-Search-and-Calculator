tools = [

    {
        "type": "function",

        "function": {

            "name": "web_search",

            "description": "Search the internet for current information.",

            "parameters": {
                "type": "object",

                "properties": {
                    "query": {
                        "type": "string"
                    }
                },

                "required": ["query"]
            }
        }
    },

    {
        "type": "function",

        "function": {

            "name": "calculator",

            "description": "Perform mathematical calculations.",

            "parameters": {
                "type": "object",

                "properties": {
                    "expression": {
                        "type": "string"
                    }
                },

                "required": ["expression"]
            }
        }
    }

]