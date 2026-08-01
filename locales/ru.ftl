start-welcome =
    Добро пожаловать, { $name }! { $pirate_flag }
    
    Это демонстрационный магазин для kwork.
    Здесь можно посмотреть работу каталога, корзины, 
    заказов и других типичных сценариев Telegram-бота.

start-return =
    С возвращением, { $name }! { $pirate_flag }

kwork-desc =
    { $link_desc } <b>{ $name }, буду ждать твоего заказа по этой ссылке!</b>


### Сводка погоды

marine-summary =
    🌊 <b>Морская сводка</b>

    Выбери акваторию, капитан.
    Получим актуальные данные о состоянии моря.

marine-error =
    { $error }Морская служба сейчас недоступна. Попробуй позже

marine-unknown-location =
    Неизвестная акватория 🌊

marine-verdict-calm =
    🟢 Море спокойно. Можно поднимать паруса.

marine-verdict-moderate =
    🟡 Море беспокойное. Держи команду начеку.

marine-verdict-danger =
    🔴 Высокие волны. Шхуну лучше оставить в порту.

marine-report =
    <b>{ $location }</b>

    Высота волн: <b>{ $wave_height } м</b>
    Направление волн: <b>{ $wave_direction }°</b>
    Период волн: <b>{ $wave_period } сек.</b>

    { $verdict }

    { $api } Данные получены через Open-Meteo Marine API.

### Ежедневный бонус

bonus-already =
    Шхуна сегодня уже возвращалась с добычей.

    Следующий поход доступен завтра.

bonus-success =
    { $bonus } <b>Шхуна вернулась из плавания!</b>

    В трюме обнаружено <b>{ $bonus_value } дублонов</b> 🪙

    Теперь в твоём сундуке:
    <b>{ $balance } дублонов</b>.

bonus-reset-denied =
    Не прибедняйся, капитан!
    В сундуке ещё { $balance } дублонов 🪙

bonus-reset-success =
    ☠️ <b>Сундук подозрительно пуст.</b>

    Капитан сделал вид, что не заметил сегодняшний поход.

    { $bonus } Шхуну снова можно отправить за добычей.

    
### Каталог товаров

catalog-title =
    🏴‍☠️ <b>Пиратская лавка</b>

    Выбирай нужный раздел, капитан.

catalog-category =
    <b>{ $category }</b>

    Выбирай товар:

catalog-product =
    <b>{ $name }</b>
    <i>{ $description }</i>

    💰 Цена: <b>{ $price } дублонов</b> 🪙
    📦 В наличии: <b>{ $stock } шт.</b>

catalog-add-success =
    { $product }: в корзине { $quantity } шт.

catalog-out-of-stock =
    Больше товара в лавке не осталось.

catalog-enter-quantity =
    Введи количество товара:

catalog-invalid-quantity =
    Введи количество целым положительным числом.

catalog-min-quantity =
    Количество должно быть больше нуля.

catalog-available-quantity =
    Столько товара добавить нельзя.

    Можно добавить ещё: <b>{ $quantity } шт.</b>

catalog-stock-limit =
    Столько товара в лавке нет.

    Сейчас в наличии: <b>{ $stock } шт.</b>

catalog-added =
    <b>{ $product }</b>

    Добавлено: <b>{ $quantity } шт.</b>

    Теперь этого товара в корзине:
    <b>{ $total } шт.</b>


### Корзина

cart-item =
    <b>{ $name }</b>
    { $price } 🪙 × { $quantity } = { $total } 🪙
    
cart-content =
    <b>КОРЗИНА</b>

    { $products }

    ━━━━━━━━━━━━━━
    💰 <b>Итого: { $total } дублонов</b>

cart-empty =
    Корзина пуста.

    Самое время заглянуть в пиратскую лавку.

cart-cleared =
    Корзина пуста.

    Матросы выбросили всё содержимое за борт.


### Оформление заказа

checkout-empty-cart =
    Корзина пуста.

checkout-insufficient-balance =
    В сундуке недостаточно дублонов 🪙

checkout-insufficient-stock =
    Пока ты думал, запасы лавки изменились.

    Проверь корзину.

checkout-success =
    🏴‍☠️ <b>Заказ #{ $order_id } успешно оформлен!</b>

    С твоего сундука списано <b>{ $total } дублонов</b> 🪙

    { $pack } Матросы уже собирают добычу.

checkout-restocked =
     <b>Пока оформлялся заказ, в порт прибыло торговое судно.</b>

    Запасы пополнены:

    { $products }

### Антиспам

antispam =
    { $antispam_desc } Слишком много запросов.
    Попробуйте снова через 30 секунд.