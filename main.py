
from dotenv import load_dotenv
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from aiogram import Bot, Dispatcher,html
import logging
import os
import asyncio
import sys
from openai import OpenAI

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
client = OpenAI(api_key=OPENAI_API_KEY)

class Reference:
    '''
    A class to store previously response from the chatGPT openAI API
    '''
    def __init__(self):
        self.response = ""

    def add_reference(self, text: str, url: str):
        self.response += f"{text}\n{url}\n"

    def get_reference(self):
        return self.reference

reference = Reference()
model_name = "gpt-3.5-turbo"


load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# All handlers should be attached to the Router (or Dispatcher)

dp = Dispatcher()



@dp.message(CommandStart())
async def command_start_handler(message: Message) -> None:
    """
    This handler receives messages with `/start` command
    """
    # Most event objects have aliases for API methods that can be called in events' context
    # For example if you want to answer to incoming message you can use `message.answer(...)` alias
    # and the target chat will be passed to :ref:`aiogram.methods.send_message.SendMessage`
    # method automatically or call API method directly via
    # Bot instance: `bot.send_message(chat_id=message.chat.id, ...)`
    await message.answer(f"Hello, {html.bold(message.from_user.full_name)}!")

def clear_past_conversation():
    reference.reference = ""

@dp.message(Command("help"))
async def help_handler(message: Message) -> None:
    await message.answer("""
    Hey, I'm a chatGPT bot. I can answer your questions and help you with your tasks.
    Here are the commands you can use:
    /start - to start the conversation
    /help - to show help
    /clear - to clear the conversation.
    I hope you enjoy using me!
    """)

@dp.message(Command("clear"))
async def clear_handler(message: Message) -> None:
    clear_past_conversation()
    await message.answer("Conversation cleared!")


@dp.message()
async def chatgpt_message(message: Message):
    """
    This function will handle the message from the user and send it to the chatGPT openAI API
    """
    # Get the message from the user
    user_message = message.text
    print(f">>> User message: {user_message}")

    # Send the message to the chatGPT openAI API
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "assistant", "content": reference.response},  # role assistant is the previous response from the chatGPT
            {"role": "user", "content": user_message} # role user is the current message from the user
            ]
    )
    print(f">>> Response: {response.choices[0].message.content}")
    reference.response = response.choices[0].message.content
    await message.answer(response.choices[0].message.content)

async def main() -> None:
    # Initialize Bot instance with default bot properties which will be passed to all API calls
    bot = Bot(token=TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    # Ensure webhook is removed before starting polling to avoid conflicts
    await bot.delete_webhook(drop_pending_updates=True)

    # And the run events dispatching
    await dp.start_polling(bot, skip_updates=False)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())