
import asyncio

from app.memory.redis_manager import RedisManager


async def main() -> None:
    redis_manager = RedisManager()

    conversation_id = "test-conversation-001"

    try:
        # 1. Test connection
        print("Redis connected:", await redis_manager.connect())

        # 2. Save messages
        await redis_manager.append_message(
            conversation_id,
            {"role": "user", "content": "Hello!"},
        )

        await redis_manager.append_message(
            conversation_id,
            {"role": "assistant", "content": "Hello! How can I help?"},
        )

        # 3. Retrieve messages
        history = await redis_manager.get_history(conversation_id)

        print("\nConversation history:")
        for message in history:
            print(message)

        # 4. Clean up test data
        await redis_manager.clear_history(conversation_id)

        print("\nTest conversation deleted.")

    finally:
        await redis_manager.close()


if __name__ == "__main__":
    asyncio.run(main())
