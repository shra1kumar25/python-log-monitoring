def process_data(data):
    try:
        number = int(data)
        result = 100 / number
        logging.info(f"Processing successful: {result}")

    except ValueError:
        logging.exception("Invalid data: Expected a number")

    except ZeroDivisionError:
        logging.exception("Processing failed: Division by zero")


process_data("10")
process_data("hello")
process_data("0")