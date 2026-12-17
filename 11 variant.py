import json


class Order:
    """Базовый класс заказа"""

    def __init__(self, data):
        self.__order_id = data["order_id"] #приватный атрибут
        self.customer_name = data["customer_name"]
        self.order_type = data["order_type"]
        self.status = data["status"]
        self.discount_percent = float(data["discount_percent"])
        self.tip_amount = float(data["tip_amount"])
        self.items = data["items"]

    def get_discount_total(self):
        """Итоговая стоимость заказа со скидкой"""
        subtotal = sum(item["quantity"] * item["price"] for item in self.items)
        return subtotal * (1 - self.discount_percent / 100)
    def __str__(self):
        return f"Заказ {self.__order_id} ({self.order_type}, {self.status})"

class DineInOrder(Order):
    """Класс-наследник для заказов в зале"""

    def __init__(self, data):
        super().__init__(data)
        self.table_number = data["table_number"]
        self.waiter_name = data["waiter_name"]


def load_orders(filename):
    """Чтение json и создание списка объектов"""
    orders = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for item in json.load(file):
                if item["order_type"] == "Dine-in":
                    orders.append(DineInOrder(item))
                else:
                    orders.append(Order(item))
    except FileNotFoundError:
        print("Ошибка: файл не найден.")
    except json.JSONDecodeError:
        print("Ошибка: некорректный формат JSON.")
    except KeyError as e:
        print(f"Ошибка: отсутствует обязательное поле {e}.")
    return orders


def analyze_orders(orders):
    """Расчеты по заданию."""
    total_revenue = 0.0    # 1. общая выручка по Completed заказам со скидкой
    dine_in_dishes = {}    # 2. проданные блюда в завершенных Dine-in заказах
    waiter_tips = {}       # 3. чаевые официантов в завершенных Dine-in заказах
    category_prices = {}   # 4. цены позиций по категориям (кроме Canceled)

    for order in orders:
        # 1.Выручка по всем завершенным заказам (Completed) со скидкой
        if order.status == "Completed":
            total_revenue += order.get_discount_total()

            #2 и 3. Только завершенные Dine-in заказы
            if isinstance(order, DineInOrder):
                if order.waiter_name:
                    waiter_tips[order.waiter_name] = (
                        waiter_tips.get(order.waiter_name, 0.0) + order.tip_amount
                    )

                for item in order.items:
                    dish = item["dish"]
                    if dish not in dine_in_dishes:
                        dine_in_dishes[dish] = {"category": item["category"], "quantity": 0}
                    dine_in_dishes[dish]["quantity"] += item["quantity"]

        #4. Цены позиций по категориям для всех заказов, кроме отмененных (Canceled)
        if order.status != "Canceled":
            for item in order.items:
                category_prices.setdefault(item["category"],[]).append(float(item["price"]))

    # 2. Самое популярное блюдо в завершенных Dine-in заказах
    top_dish_name = max(
        dine_in_dishes, key=lambda d: dine_in_dishes[d]["quantity"], default="Нет"
    )
    top_dish = (
        {
            "dish": top_dish_name,
            "category": dine_in_dishes[top_dish_name]["category"],
            "total_quantity": dine_in_dishes[top_dish_name]["quantity"],
        }
        if top_dish_name != "Нет"
        else {}
    )

    #3. Официант с наибольшей суммой чаевых в завершенных Dine-in заказах
    top_waiter = max(waiter_tips.items(), key=lambda x: x[1],default=("Нет", 0.0))

    #4. Средняя цена позиции по каждой категории (кроме Canceled)
    avg_category_prices = {
        cat: round(sum(prices) / len(prices), 2)
        for cat, prices in category_prices.items()
    }

    return {
        "total_computers_revenue": round(total_revenue, 2),
        "most_popular_dine_in_dish": top_dish,
        "top_waiter_by_tips": {
            "waiter_name": top_waiter[0],
            "total_tips": round(top_waiter[1], 2),
        },
        "average_item_price_by_category": avg_category_prices,
    }


def save_results(results, filename):
    """Запись результата в result.json."""
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(results, file,ensure_ascii=False, indent=4)


def main():
    orders = load_orders("V_11_data (1).json")
    if orders:
        results = analyze_orders(orders)
        save_results(results, "result.json")
if __name__ == "__main__":
    main()