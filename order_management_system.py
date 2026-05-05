from abc import ABC, abstractmethod

# PATTERN 1: SINGLETON

class OrderDatabase:

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._orders = []
            print("[Database] Initialized for the first time.")
        return cls._instance

    @classmethod
    def get_instance(cls):
        return cls()

    def save_order(self, order):
        self._orders.append(order)
        print(f"[Database] Saved order {order.order_id}.")

    def get_all_orders(self):
        return list(self._orders)

    def show_all(self):
        print("\n--- All Orders in Database ---")
        for order in self._orders:
            print(f"  {order.order_id}  |  Type: {order.get_type()}"
                  f"  |  Status: {order.status}")
        print("------------------------------")


# PATTERN 2: OBSERVER


class Observer(ABC):
    """Every observer must implement this update method."""

    @abstractmethod
    def update(self, order_id, new_status):
        pass


class CustomerObserver(Observer):
    """Sends a simulated email notification to the customer."""

    def __init__(self, name, email):
        self.name  = name
        self.email = email

    def update(self, order_id, new_status):
        print(f"  [Email to {self.name} ({self.email})]: "
              f"Your order {order_id} is now '{new_status}'.")


class AdminObserver(Observer):
    """Sends a simulated alert to the admin dashboard."""

    def __init__(self, admin_id):
        self.admin_id = admin_id

    def update(self, order_id, new_status):
        print(f"  [Admin Dashboard - {self.admin_id}]: "
              f"Order {order_id} status updated to '{new_status}'.")


# PATTERN 3: FACTORY METHOD

class Order(ABC):
    """
    Base class for all order types.
    Also acts as the Subject in the Observer pattern.
    """

    _next_id = 1

    def __init__(self):
        self.order_id   = f"ORD-{Order._next_id:03d}"
        Order._next_id += 1
        self._status    = "Pending"
        self._observers = []

    # --- Observer management ---

    def add_observer(self, observer):
        self._observers.append(observer)

    def remove_observer(self, observer):
        self._observers.remove(observer)

    def notify_observers(self):
        for obs in self._observers:
            obs.update(self.order_id, self._status)


    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        self._status = value
        print(f"\n[{self.order_id}] Status changed to '{value}'.")
        self.notify_observers()


    @abstractmethod
    def process(self):
        pass

    @abstractmethod
    def get_type(self):
        pass


class StandardOrder(Order):

    def get_type(self):
        return "Standard"

    def process(self):
        print(f"[{self.order_id}] Standard order created."
              " Estimated delivery: 5 to 7 business days.")


class ExpressOrder(Order):

    def get_type(self):
        return "Express"

    def process(self):
        print(f"[{self.order_id}] Express order created."
              " Estimated delivery: 1 to 2 business days.")


class DigitalOrder(Order):

    def get_type(self):
        return "Digital"

    def process(self):
        print(f"[{self.order_id}] Digital order created."
              " Delivery is instant via download link.")


class OrderFactory(ABC):

    @abstractmethod
    def create_order(self):
        """Subclasses decide which Order type to return."""
        pass

    def place_order(self):
        """
        Template method: create the order, process it,
        then save it to the shared database.
        """
        order = self.create_order()
        order.process()
        OrderDatabase.get_instance().save_order(order)
        return order


class StandardOrderFactory(OrderFactory):

    def create_order(self):
        return StandardOrder()


class ExpressOrderFactory(OrderFactory):

    def create_order(self):
        return ExpressOrder()


class DigitalOrderFactory(OrderFactory):

    def create_order(self):
        return DigitalOrder()


def main():
    db1 = OrderDatabase.get_instance()
    db2 = OrderDatabase.get_instance()
    print(f"\nSingleton check - db1 is db2: {db1 is db2}")

    mohamed_f = CustomerObserver("Mohamed Fawzi", "mohamedfawzi@gmail.com")
    mohamed_a = CustomerObserver("Mohamed Ayman", "mohamedayman@gmail.com")
    moataz    = CustomerObserver("Moataz Nageh", "moataznageh@gmail.com")
    omar      = CustomerObserver("Omar Aboelliel", "omaraboelliel@gmail.com")
    admin     = AdminObserver("Admin-01")

    print("\n--- Placing Orders ---")

    standard_order = StandardOrderFactory().place_order()
    standard_order.add_observer(mohamed_f)
    standard_order.add_observer(admin)

    express_order = ExpressOrderFactory().place_order()
    express_order.add_observer(mohamed_a)
    express_order.add_observer(admin)

    digital_order = DigitalOrderFactory().place_order()
    digital_order.add_observer(moataz)
    digital_order.add_observer(admin)

    express_order2 = ExpressOrderFactory().place_order()
    express_order2.add_observer(omar)
    express_order2.add_observer(admin)

    print("\nUpdating Order Statuses ---")

    standard_order.status = "Shipped"
    express_order.status  = "Out for Delivery"
    digital_order.status  = "Delivered"
    express_order2.status = "Shipped"
    standard_order.status = "Delivered"
    express_order2.status = "Delivered"

    db1.show_all()

if __name__ == "__main__":
    main()
