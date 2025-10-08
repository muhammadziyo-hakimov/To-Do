from aiogram import F, Dispatcher, Bot
from aiogram.types import  Message, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, KeyboardButton
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import asyncio
import logging

from database import env, query, query_get, query_get_one

class Vazifa(StatesGroup):
    name = State()
    descr = State()
    deadline = State()
    
class Edit_Vazifa(StatesGroup):
    name = State()
    descr = State()
    deadline = State()

dp = Dispatcher()

@dp.message(CommandStart())
async def start(m:Message):
    text = """
Salom, botga xush kelibsiz!

Botning imkoniyatlari:

• Add - vazifa qo'shish
• All  - barcha vazifalar, ularni o'chirish va tahrirlash
    
    """
    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Add", callback_data="data_add"), InlineKeyboardButton(text="All", callback_data="data_all")]
    ])

    await m.answer(text=text, reply_markup=buttons)


def edit_delete_inb(id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"Edit", callback_data=f"change_{id}"), InlineKeyboardButton(text="Delete", callback_data=f"delete_{id}")]
    ])


@dp.callback_query(F.data.startswith("data"))
async def data_getting(c:CallbackQuery, state:FSMContext):
    data = c.data.split('_')[1]

    if data == "add":
        await state.set_state(Vazifa.name)
        await c.message.edit_reply_markup(None)
        await c.message.answer(text="Iltimos, vazifa nomini kiriting: ")
    else:
        dt = query_get("select * from vazifalar where user_id = %s", (c.from_user.id, ))

        if dt:
            for i in dt:
                await c.message.edit_reply_markup(None)
                await c.message.answer(text="Sizning vazifalaringiz: ")
                await c.message.answer(text=f"Name: {i[1]} \n Description: {i[2]}\n Deadline: {i[3]}\n Status: {i[4]}", reply_markup=edit_delete_inb(i[0]))
        else:
            await c.message.edit_reply_markup(None)
            await c.message.answer(text="Sizning vazifalaringiz yo'q!")


@dp.message(Vazifa.name)
async def get_name(m:Message, state:FSMContext):
    await state.update_data(name = m.text)
    await state.set_state(Vazifa.descr)

    await m.answer(text="Endi Description kiriting: ")


@dp.message(Vazifa.descr)
async def get_desc(m:Message, state:FSMContext):
    await state.update_data(descr = m.text)
    await state.set_state(Vazifa.deadline)

    await m.answer("Endi Deadline kiriting: ")


@dp.message(Vazifa.deadline)
async def get_dead(m:Message, state:FSMContext):
    await state.update_data(deadline = m.text)

    data = await state.get_data()

    query("insert into vazifalar (name, descr, deadline, user_id) values(%s, %s, %s, %s)", (data.get('name'), data.get('descr'), data.get('deadline'), m.from_user.id))
    await state.clear()
    await m.answer("Saqlandi!")




@dp.callback_query(F.data.startswith("delete"))
async def delete_vazifa(c:CallbackQuery):
    query("delete from vazifalar where id = %s", (int(c.data.split("_")[-1]), ))

    await c.message.edit_reply_markup(reply_markup=None)
    await c.answer("Deleted!")


@dp.callback_query(F.data.startswith("change"))
async def edit_section(c:CallbackQuery):
    def edit_kb(v_id): 
        return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Name", callback_data=f"edit_name_{v_id}"), InlineKeyboardButton(text="Description", callback_data=f"edit_descr_{v_id}")],
        [InlineKeyboardButton(text="Deadline", callback_data=f"edit_deadline_{v_id}"), InlineKeyboardButton(text="Status", callback_data=f"edit_status_{v_id}")]
    ])
    id = c.data.split("_")[-1]
    data = query_get_one("select * from vazifalar where id = %s", (id, ))
    await c.message.delete()
    await c.message.answer("O'zgartirmoqchi bo'lan item ni tanlang: ", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Saqlash")]], resize_keyboard=True))
    await c.message.answer(text=f"Name: {data[1]} \n\n Description: {data[2]}\n\n Deadline: {data[3]}\n\n Status: {data[4]}", reply_markup=edit_kb(id))
    


    

async def main():
    bot = Bot(env.str("TOKEN"))


    logging.basicConfig(level=logging.INFO)
    await dp.start_polling(bot)
    


if __name__ == "__main__":
    asyncio.run(main())