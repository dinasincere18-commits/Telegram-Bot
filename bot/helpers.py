from html import escape
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import User, Item, ExchangeProposal
from keyboards import CONDITIONS, CATEGORY_EMOJI, CATEGORY_RU


async def get_or_create_user(session: AsyncSession, telegram_user) -> User:
    result = await session.execute(select(User).where(User.telegram_id == telegram_user.id))
    user = result.scalar_one_or_none()
    if not user:
        user = User(
            telegram_id=telegram_user.id,
            username=telegram_user.username,
            first_name=telegram_user.first_name,
            last_name=telegram_user.last_name,
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    return user


async def get_user_items(session: AsyncSession, user_id: int) -> list[Item]:
    result = await session.execute(
        select(Item).where(Item.owner_id == user_id).order_by(Item.created_at.desc())
    )
    return result.scalars().all()


async def get_marketplace_items(session: AsyncSession, user_id: int, filter_type: str = "all",
                                 filter_value: str = None) -> list[Item]:
    query = select(Item).where(Item.owner_id != user_id)

    if filter_type == "sale":
        query = query.where(Item.status == "for_sale")
    elif filter_type == "exchange":
        query = query.where(Item.status == "for_exchange")
    elif filter_type == "category" and filter_value:
        query = query.where(Item.category == filter_value).where(
            Item.status.in_(["for_sale", "for_exchange"])
        )
    elif filter_type == "size" and filter_value:
        query = query.where(Item.size == filter_value).where(
            Item.status.in_(["for_sale", "for_exchange"])
        )
    else:
        query = query.where(Item.status.in_(["for_sale", "for_exchange"]))

    query = query.order_by(Item.created_at.desc())
    result = await session.execute(query)
    return result.scalars().all()


def format_item_card(item: Item, owner: User = None) -> str:
    emoji = CATEGORY_EMOJI.get(item.category, "👕")
    category_ru = CATEGORY_RU.get(item.category, item.category)
    status_label = {
        "closet": "🏠 В гардеробе",
        "for_sale": "💰 На продажу",
        "for_exchange": "🔄 На обмен"
    }.get(item.status, item.status)

    condition_label = (
        CONDITIONS[int(item.condition)]
        if item.condition and item.condition.isdigit()
        else item.condition or "—"
    )

    lines = [
        f"{emoji} <b>{escape(item.name or '')}</b>",
        f"📂 Категория: {escape(str(category_ru))}",
    ]
    if item.brand:
        lines.append(f"🏷 Бренд: {escape(item.brand)}")
    if item.color:
        lines.append(f"🎨 Цвет: {escape(item.color)}")
    if item.size:
        lines.append(f"📏 Размер: {escape(item.size)}")
    lines.append(f"🔧 Состояние: {escape(str(condition_label))}")
    if item.description:
        lines.append(f"📝 {escape(item.description)}")
    if item.price:
        lines.append(f"💵 Цена: {escape(str(item.price))} ₴")
    lines.append(f"📊 Статус: {status_label}")
    if owner:
        name = owner.first_name or ""
        if owner.last_name:
            name += f" {owner.last_name}"
        lines.append(f"👤 Владелец: {escape(name)}")
        if owner.username:
            lines.append(f"   @{escape(owner.username)}")
    return "\n".join(lines)
