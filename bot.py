import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton
import sqlite3
import os
from datetime import datetime

# Настройки
BOT_TOKEN = "7956796612:AAHHBrkxVOVN3CvKqDycqUodaznqDRaciIs"
ADMIN_IDS = [7956796612]  # Добавьте сюда ID админов через запятую [id1, id2, ...]
SUPPORT_USERNAME = "@tritophia"

# Инициализация бота
bot = telebot.TeleBot(BOT_TOKEN)

# База данных
def init_db():
    conn = sqlite3.connect('trustify.db')
    cur = conn.cursor()
    
    # Пользователи
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            ton_wallet TEXT,
            card_number TEXT,
            successful_deals INTEGER DEFAULT 0,
            referral_count INTEGER DEFAULT 0,
            earned_ton REAL DEFAULT 0.0,
            language TEXT DEFAULT 'russian',
            registered_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Рефералы
    cur.execute('''
        CREATE TABLE IF NOT EXISTS referrals (
            referrer_id INTEGER,
            referred_id INTEGER,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (referrer_id, referred_id)
        )
    ''')
    
    conn.commit()
    conn.close()

# Получение пользователя
def get_user(user_id):
    conn = sqlite3.connect('trustify.db')
    cur = conn.cursor()
    cur.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
    user = cur.fetchone()
    conn.close()
    return user

# Создание пользователя
def create_user(user_id, username):
    conn = sqlite3.connect('trustify.db')
    cur = conn.cursor()
    cur.execute('''
        INSERT OR IGNORE INTO users (user_id, username) 
        VALUES (?, ?)
    ''', (user_id, username))
    conn.commit()
    conn.close()

# Обновление данных пользователя
def update_user(user_id, **kwargs):
    conn = sqlite3.connect('trustify.db')
    cur = conn.cursor()
    
    for key, value in kwargs.items():
        cur.execute(f'UPDATE users SET {key} = ? WHERE user_id = ?', (value, user_id))
    
    conn.commit()
    conn.close()

# Клавиатуры
def main_menu_keyboard(language='russian'):
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    
    if language == 'russian':
        keyboard.row(KeyboardButton("👤 Управление реквизитами"))
        keyboard.row(KeyboardButton("💰 Создать сделку"))
        keyboard.row(KeyboardButton("🎁 Реферальная система"))
        keyboard.row(KeyboardButton("🌐 Change language"), KeyboardButton("🆘 Поддержка"))
    else:
        keyboard.row(KeyboardButton("👤 Manage Details"))
        keyboard.row(KeyboardButton("💰 Create Deal"))
        keyboard.row(KeyboardButton("🎁 Referral System"))
        keyboard.row(KeyboardButton("🌐 Сменить язык"), KeyboardButton("🆘 Support"))
    
    return keyboard

def requisites_keyboard(language='russian'):
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    
    if language == 'russian':
        keyboard.row(KeyboardButton("➕ TON-кошелек"), KeyboardButton("💳 Банковская карта"))
        keyboard.row(KeyboardButton("⬅️ Назад в меню"))
    else:
        keyboard.row(KeyboardButton("➕ TON Wallet"), KeyboardButton("💳 Bank Card"))
        keyboard.row(KeyboardButton("⬅️ Back to Menu"))
    
    return keyboard

def payment_methods_keyboard(language='russian'):
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    
    if language == 'russian':
        keyboard.row(KeyboardButton("💎 TON-кошелек"))
        keyboard.row(KeyboardButton("💳 На карту"))
        keyboard.row(KeyboardButton("⭐ Звезды"))
        keyboard.row(KeyboardButton("⬅️ Назад в меню"))
    else:
        keyboard.row(KeyboardButton("💎 TON Wallet"))
        keyboard.row(KeyboardButton("💳 To Card"))
        keyboard.row(KeyboardButton("⭐ Stars"))
        keyboard.row(KeyboardButton("⬅️ Back to Menu"))
    
    return keyboard

def language_keyboard():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row(KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇺🇸 English"))
    keyboard.row(KeyboardButton("⬅️ Назад в меню"))
    return keyboard

# Обработчики команд
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    username = message.from_user.username
    
    # Реферальная система
    if len(message.text.split()) > 1:
        ref_code = message.text.split()[1]
        if ref_code.startswith('ref_'):
            referrer_id = int(ref_code.replace('ref_', ''))
            if referrer_id != user_id:
                conn = sqlite3.connect('trustify.db')
                cur = conn.cursor()
                
                # Проверяем, не был ли уже приглашен
                cur.execute('SELECT * FROM referrals WHERE referrer_id = ? AND referred_id = ?', 
                           (referrer_id, user_id))
                if not cur.fetchone():
                    # Добавляем реферала
                    cur.execute('INSERT INTO referrals (referrer_id, referred_id) VALUES (?, ?)', 
                               (referrer_id, user_id))
                    # Обновляем счетчик рефералов
                    cur.execute('UPDATE users SET referral_count = referral_count + 1 WHERE user_id = ?', 
                               (referrer_id,))
                    conn.commit()
                
                conn.close()
    
    create_user(user_id, username)
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        welcome_text = """
# Trustify  
**BOT**  
**Market**

Добро пожаловать в Trustify Market – надежный P2P-гарант  

- Покупайте и продавайте всё, что угодно – безопасно!  
От Telegram-подарков и NFT до токенов и фиата – сделки проходят легко и без риска.  

- Удобное управление кошельками  
- Реферальная система  
- Безопасные сделки с гарантией  

Выберите нужный раздел ниже:  
        """
    else:
        welcome_text = """
# Trustify  
**BOT**  
**Market**

Welcome to Trustify Market – reliable P2P escrow  

- Buy and sell anything – safely!  
From Telegram gifts and NFTs to tokens and fiat – deals go smoothly and risk-free.  

- Convenient wallet management  
- Referral system  
- Secure guaranteed deals  

Choose the section below:  
        """
    
    bot.send_message(user_id, welcome_text, 
                    reply_markup=main_menu_keyboard(language), 
                    parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text in ["👤 Управление реквизитами", "👤 Manage Details"])
def manage_requisites(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        text = """
# Trustify  
**BOT**  
**Market**

---

### Управление реквизитами  

*Используйте кнопки ниже чтобы добавить/изменить реквизиты*  

"""
        ton_status = "✅" if user and user[2] else "❌"
        card_status = "✅" if user and user[3] else "❌"
        
        text += f"\n- {ton_status} Добавить/изменить TON-кошелек"
        text += f"\n- {card_status} Добавить/изменить карту"
        
    else:
        text = """
# Trustify  
**BOT**  
**Market**

---

### Manage Details  

*Use the buttons below to add/change details*  

"""
        ton_status = "✅" if user and user[2] else "❌"
        card_status = "✅" if user and user[3] else "❌"
        
        text += f"\n- {ton_status} Add/Change TON Wallet"
        text += f"\n- {card_status} Add/Change Card"
    
    bot.send_message(user_id, text, 
                    reply_markup=requisites_keyboard(language), 
                    parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text in ["💰 Создать сделку", "💰 Create Deal"])
def create_deal(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        text = """
Trustify  
BOT  
Market  

Выберите метод получения оплаты:  
"""
    else:
        text = """
Trustify  
BOT  
Market  

Choose payment method:  
"""
    
    bot.send_message(user_id, text, 
                    reply_markup=payment_methods_keyboard(language), 
                    parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text in ["🎁 Реферальная система", "🎁 Referral System"])
def referral_system(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    
    if not user:
        create_user(user_id, message.from_user.username)
        user = get_user(user_id)
    
    language = user[7]
    ref_link = f"https://t.me/TrustifyGiftBot?start=ref_{user_id}"
    
    if language == 'russian':
        text = f"""
# Trustify  
**BOT**  
**Market**

---

### Ваша реферальная ссылка:  
{ref_link}  

---

### Количество рефералов: {user[5]}  
### Заработано с рефералов: {user[6]} TON  
40% от комиссии бота  

"""
    else:
        text = f"""
# Trustify  
**BOT**  
**Market**

---

### Your referral link:  
{ref_link}  

---

### Referrals count: {user[5]}  
### Earned from referrals: {user[6]} TON  
40% of bot commission  

"""
    
    bot.send_message(user_id, text, 
                    reply_markup=main_menu_keyboard(language), 
                    parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text in ["🌐 Change language", "🌐 Сменить язык"])
def change_language(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        text = """
# Trustify  
**BOT**  
**Market**

---

Выберите языки  

- **Русский**  
- **English**  

"""
    else:
        text = """
# Trustify  
**BOT**  
**Market**

---

Choose language  

- **Russian**  
- **English**  

"""
    
    bot.send_message(user_id, text, 
                    reply_markup=language_keyboard(), 
                    parse_mode='Markdown')

@bot.message_handler(func=lambda message: message.text in ["🆘 Поддержка", "🆘 Support"])
def support(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        text = f"""
# Trustify  
**BOT**  
**Market**

По всем вопросам обращайтесь к поддержке:  
{SUPPORT_USERNAME}

Мы поможем решить любые проблемы!
"""
    else:
        text = f"""
# Trustify  
**BOT**  
**Market**

For all questions contact support:  
{SUPPORT_USERNAME}

We'll help solve any problems!
"""
    
    bot.send_message(user_id, text, 
                    reply_markup=main_menu_keyboard(language), 
                    parse_mode='Markdown')

# Обработка выбора языка
@bot.message_handler(func=lambda message: message.text in ["🇷🇺 Русский", "🇺🇸 English"])
def set_language(message):
    user_id = message.from_user.id
    language = 'russian' if message.text == "🇷🇺 Русский" else 'english'
    
    update_user(user_id, language=language)
    
    if language == 'russian':
        text = "Язык изменен на Русский"
    else:
        text = "Language changed to English"
    
    bot.send_message(user_id, text, reply_markup=main_menu_keyboard(language))

# Обработка возврата в меню
@bot.message_handler(func=lambda message: message.text in ["⬅️ Назад в меню", "⬅️ Back to Menu"])
def back_to_menu(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    start_command(message)

# Обработка TON кошелька
@bot.message_handler(func=lambda message: message.text in ["➕ TON-кошелек", "➕ TON Wallet"])
def add_ton_wallet(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        text = "Введите ваш TON кошелек:"
    else:
        text = "Enter your TON wallet:"
    
    bot.send_message(user_id, text)
    bot.register_next_step_handler(message, process_ton_wallet)

def process_ton_wallet(message):
    user_id = message.from_user.id
    ton_wallet = message.text.strip()
    
    # Простая валидация TON кошелька
    if len(ton_wallet) > 10:
        update_user(user_id, ton_wallet=ton_wallet)
        user = get_user(user_id)
        language = user[7]
        
        if language == 'russian':
            text = "✅ TON кошелек успешно сохранен!"
        else:
            text = "✅ TON wallet saved successfully!"
    else:
        if language == 'russian':
            text = "❌ Неверный формат кошелька. Попробуйте снова."
        else:
            text = "❌ Invalid wallet format. Try again."
    
    bot.send_message(user_id, text, reply_markup=requisites_keyboard(language))

# Обработка банковской карты
@bot.message_handler(func=lambda message: message.text in ["💳 Банковская карта", "💳 Bank Card"])
def add_card(message):
    user_id = message.from_user.id
    user = get_user(user_id)
    language = user[7] if user else 'russian'
    
    if language == 'russian':
        text = "Введите номер вашей банковской карты:"
    else:
        text = "Enter your bank card number:"
    
    bot.send_message(user_id, text)
    bot.register_next_step_handler(message, process_card)

def process_card(message):
    user_id = message.from_user.id
    card_number = message.text.strip().replace(' ', '')
    
    # Простая валидация номера карты
    if card_number.isdigit() and len(card_number) >= 16:
        update_user(user_id, card_number=card_number)
        user = get_user(user_id)
        language = user[7]
        
        if language == 'russian':
            text = "✅ Номер карты успешно сохранен!"
        else:
            text = "✅ Card number saved successfully!"
    else:
        if language == 'russian':
            text = "❌ Неверный формат карты. Попробуйте снова."
        else:
            text = "❌ Invalid card format. Try again."
    
    bot.send_message(user_id, text, reply_markup=requisites_keyboard(language))

# Админ команды
@bot.message_handler(commands=['buy'])
def confirm_deal(message):
    user_id = message.from_user.id
    
    if user_id not in ADMIN_IDS:
        bot.reply_to(message, "❌ У вас нет прав для выполнения этой команды")
        return
    
    try:
        args = message.text.split()[1:]
        if len(args) < 1:
            bot.reply_to(message, "Использование: /buy <user_id>")
            return
        
        target_user_id = int(args[0])
        update_user(target_user_id, successful_deals=0)  # Сбрасываем или устанавливаем сделки
        
        bot.reply_to(message, f"✅ Сделка для пользователя {target_user_id} подтверждена!")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")

@bot.message_handler(commands=['set_sdel'])
def set_deals(message):
    user_id = message.from_user.id
    
    if user_id not in ADMIN_IDS:
        bot.reply_to(message, "❌ У вас нет прав для выполнения этой команды")
        return
    
    try:
        args = message.text.split()[1:]
        if len(args) < 2:
            bot.reply_to(message, "Использование: /set_sdel <user_id> <количество_сделок>")
            return
        
        target_user_id = int(args[0])
        deals_count = int(args[1])
        
        update_user(target_user_id, successful_deals=deals_count)
        
        bot.reply_to(message, f"✅ Количество успешных сделок для пользователя {target_user_id} установлено: {deals_count}")
        
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")

# Запуск бота
if __name__ == "__main__":
    print("Запуск Trustify бота...")
    init_db()
    bot.infinity_polling()