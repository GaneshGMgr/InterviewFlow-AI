# scripts/test_generator.py


from app.rag.generator import ResponseGenerator


def main() -> None:
    generator = ResponseGenerator()

    context = """
    Interview Booking Requirements:

    Candidates must provide all four of the following details:
    1. Candidate's full name
    2. Email address
    3. Preferred interview date
    4. Preferred interview time

    All four details are required for interview booking.
    """

    question = "What information do I need to provide to book an interview?"

    print("Question:", question)
    print("\nGenerating answer using Ollama...\n")

    answer = generator.generate(
        question=question,
        context=context,
    )

    print("Generated answer:")
    print(answer)


if __name__ == "__main__":
    main()
