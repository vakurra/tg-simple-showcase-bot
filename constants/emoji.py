from dataclasses import dataclass
from aiogram.types import RichTextCustomEmoji

@dataclass(frozen=True)
class Emoji:
    custom_id: str
    fallback: str

    def html(self) -> str:
        return (
            f'<tg-emoji emoji-id="{self.custom_id}">'
            f"{self.fallback}"
            "</tg-emoji>"
        )

    def rich(self) -> RichTextCustomEmoji:
        return RichTextCustomEmoji(
            custom_emoji_id=self.custom_id,
            alternative_text=self.fallback,
        )



# ГЛАВНОЕ МЕНЮ
SHOP = Emoji("5983399041197675256", "")  # кнопка Магазин
LINK = Emoji("6028171274939797252", "🔗")  # кнопка Ссылка на kwork

LINK_DESC = Emoji("5271604874419647061", "🔗")  # описание ссылки на kwork


# ОПИСАНИЯ
ANTISPAM_DESC = Emoji("5251203410396458957", "🛡")  # описание антиспама
CANCEL_DESC = Emoji("5399849634350768407", "❌")  # описание отмены действия
SEND_DESC = Emoji("5774022692642492953", "✅")  # описание отправки
ERROR = Emoji("5399849634350768407", "⚠️")  # описание ошибка
SUCCESS = Emoji("5980930633298350051", "✅")  # описание успех
PAYMENT_SUCCESS = Emoji("5206607081334906820", "ℹ️")  # описание
PIRATE_FLAG = Emoji("5386372293263892965", "🏴‍☠️")  # описание пиратской ерунды(флаг пиратов)
API = Emoji("5287480366330816274", "📡")  # описание АПИ
PACK = Emoji("5463172695132745432", "📦")  # описание упаковки

# ИНЛАЙН ДЕЙСТВИЯ
ADD = Emoji("5775937998948404844", "➕")  # кнопка добавить
DELETE = Emoji("5879896690210639947","🗑")  # кнопка удалить
UPDATE = Emoji("5879841310902324730","✏️")  # кнопка изменения
CANCEL = Emoji("5778527486270770928", "❌")  # кнопка отмены действия
BACK = Emoji("5960671702059848143", "⬅️")  # кнопка возврата на 1 шаг
SEND = Emoji("5774022692642492953", "✅")  # кнопка отправки
SUBSCRIBE = Emoji("5920090136627908485", "➕")  # кнопка Подписаться
FOLLOW = Emoji("5372917041193828849", "")  # кнопка Перейти 
BONUS = Emoji("5188322825735267247", "⛵")  # кнопка Ежедневный бонус
ORDERS = Emoji("5924720918826848520", "📦")  # кнопка История заказов
ORDER = Emoji("5884479287171485878", "📦")  # кнопка конкретного заказа

# ПРОЧЕЕ

CONTACT = Emoji("6037418554276452311", "📱")  # кнопка отправки контакта

