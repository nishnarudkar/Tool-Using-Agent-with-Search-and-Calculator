import math

def calculator(expression):

    try:
        result = eval(
            expression,
            {"__builtins__": {}},
            {"math": math}
        )

        return str(result)

    except Exception as e:
        return str(e)