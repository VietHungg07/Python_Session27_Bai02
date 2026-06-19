from abc import ABC, abstractmethod


class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, product_name):
        self.product_code = product_code
        self.__stock_quantity = 0
        self.product_name = product_name

    @property
    def product_name(self):
        return self._product_name

    @product_name.setter
    def product_name(self, value):
        self._product_name = " ".join(value.strip().upper().split())

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _set_stock_quantity(self, quantity):
        self.__stock_quantity = quantity

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return len(product_code) == 10 and product_code[0].isalpha()

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, product_name, required_temperature):
        super().__init__(product_code, product_name)
        self.required_temperature = required_temperature

    def import_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng không hợp lệ!")
            return

        self._set_stock_quantity(self.stock_quantity + quantity)
        print("Nhập kho thành công!")

    def export_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng không hợp lệ!")
            return

        loss = quantity * 0.05
        total = quantity + loss

        if total > self.stock_quantity:
            print("Không đủ tồn kho!")
            return

        self._set_stock_quantity(self.stock_quantity - total)

        print("Xuất kho thành công!")
        print(f"Số lượng yêu cầu: {quantity}")
        print(f"Số lượng hao hụt bảo quản (5%): {loss}")
        print(f"Tổng số lượng khấu trừ trong kho: {total}")

    def apply_cooling_cost(self):
        cost = self.stock_quantity * 3000

        print("--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
        print(f"Số lượng tồn kho hiện tại: {self.stock_quantity}")
        print(f"Nhiệt độ yêu cầu: {self.required_temperature}")
        print(f"Chi phí làm lạnh phát sinh trong ngày: {cost:,.0f} VND")


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, product_name, max_safety_limit):
        super().__init__(product_code, product_name)
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng không hợp lệ!")
            return

        if self.stock_quantity + quantity > self.max_safety_limit:
            print("Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép.")
            print(f"Tối đa: {self.max_safety_limit}")
            return

        self._set_stock_quantity(self.stock_quantity + quantity)
        print("Nhập kho thành công!")

    def export_stock(self, quantity):
        if quantity <= 0:
            print("Số lượng không hợp lệ!")
            return

        if quantity > self.stock_quantity:
            print("Không đủ tồn kho!")
            return

        self._set_stock_quantity(self.stock_quantity - quantity)
        print("Xuất kho thành công!")


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(
        self,
        product_code,
        product_name,
        required_temperature,
        max_safety_limit
    ):
        BaseProduct.__init__(self, product_code, product_name)
        self.required_temperature = required_temperature
        self.max_safety_limit = max_safety_limit

    def import_stock(self, quantity):
        HazardousProduct.import_stock(self, quantity)

    def export_stock(self, quantity):
        ColdStorageProduct.export_stock(self, quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")


class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm {product.product_code}...")


def dispatch_to_carrier(carrier_agent, product, quantity):
    try:
        carrier_agent.ship_package(product, quantity)
        product.export_stock(quantity)

        print("Xác thực đối tác bằng Duck Typing thành công!")
        print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {quantity}")
        print(f"Số lượng tồn kho cập nhật: {product.stock_quantity}")

    except AttributeError:
        print("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật")


def show_product_info(product):
    print("--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
    print(f"Loại sản phẩm: {type(product).__name__}")
    print(f"Chuỗi kho: {product.warehouse_name}")
    print(f"Mã sản phẩm: {product.product_code}")
    print(f"Tên sản phẩm: {product.product_name}")
    print(f"Số lượng tồn kho: {product.stock_quantity}")

    if hasattr(product, "required_temperature"):
        print(f"Nhiệt độ yêu cầu: {product.required_temperature}")

    if hasattr(product, "max_safety_limit"):
        print(f"Hạn mức an toàn tối đa: {product.max_safety_limit}")

    print("MRO:")
    for cls in type(product).mro():
        print(cls.__name__)


products = []
current_product = None

while True:
    print()
    print("===== AMAZON INVENTORY SIMULATOR PRO =====")
    print("1. Đăng ký mã hàng hóa mới")
    print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
    print("3. Giao dịch Nhập / Xuất kho")
    print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
    print("5. Kiểm tra gộp lô hàng & So sánh tồn kho")
    print("6. Điều phối vận chuyển qua Đối tác thứ ba")
    print("7. Thoát chương trình")
    print("==========================================")

    choice = input("Chọn chức năng (1-7): ")

    if choice == "1":
        print("--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
        print("1. Cold Storage Product")
        print("2. Hazardous Product")
        print("3. Hybrid Premium Product")

        product_type = input("Chọn loại sản phẩm (1-3): ")

        product_code = input("Nhập mã sản phẩm 10 ký tự: ")

        if not BaseProduct.validate_product_code(product_code):
            print("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng chữ.")
            continue

        product_name = input("Nhập tên sản phẩm: ")

        if product_type == "1":
            temperature = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))

            current_product = ColdStorageProduct(
                product_code,
                product_name,
                temperature
            )

            print("Đăng ký sản phẩm Đông Lạnh thành công!")

        elif product_type == "2":
            limit = int(input("Nhập hạn mức an toàn tối đa: "))

            current_product = HazardousProduct(
                product_code,
                product_name,
                limit
            )

            print("Đăng ký sản phẩm Nguy Hiểm thành công!")

        elif product_type == "3":
            temperature = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
            limit = int(input("Nhập hạn mức an toàn tối đa: "))

            current_product = HybridPremiumProduct(
                product_code,
                product_name,
                temperature,
                limit
            )

            print("Đăng ký sản phẩm Hybrid thành công!")

        else:
            print("Loại sản phẩm không hợp lệ!")
            continue

        products.append(current_product)

        print(f"Tên sản phẩm: {current_product.product_name}")

    elif choice == "2":
        if current_product is None:
            print("Chưa có sản phẩm nào được chọn!")
            continue

        show_product_info(current_product)

    elif choice == "3":
        if current_product is None:
            print("Chưa có sản phẩm nào được chọn!")
            continue

        print("--- GIAO DỊCH NHẬP / XUẤT KHO ---")
        print("1. Nhập kho")
        print("2. Xuất kho")

        action = input("Chọn giao dịch (1-2): ")

        quantity = float(input("Nhập số lượng: "))

        if action == "1":
            current_product.import_stock(quantity)

        elif action == "2":
            current_product.export_stock(quantity)

        else:
            print("Lựa chọn không hợp lệ!")

    elif choice == "4":
        if current_product is None:
            print("Chưa có sản phẩm nào được chọn!")
            continue

        if isinstance(current_product, ColdStorageProduct):
            current_product.apply_cooling_cost()
        else:
            print("Tính năng này chỉ áp dụng cho sản phẩm đông lạnh!")

    elif choice == "5":
        if len(products) < 2:
            print("Cần ít nhất 2 sản phẩm trong hệ thống!")
            continue

        print("--- ĐỒNG BỘ & SO SÁNH TỒN KHO ---")

        for index, product in enumerate(products):
            print(
                f"{index}. "
                f"{product.product_code} - "
                f"{product.product_name} - "
                f"Tồn kho: {product.stock_quantity}"
            )

        try:
            idx = int(input("Chọn sản phẩm đối ứng: "))
            other_product = products[idx]

            if current_product < other_product:
                print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm hiện tại ÍT HƠN.")
            else:
                print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm hiện tại KHÔNG ÍT HƠN.")

            total = current_product + other_product

            print(
                f"[Kết quả Tổng hợp (__add__)]: "
                f"Tổng số lượng tồn kho là {total}"
            )

        except (ValueError, IndexError):
            print("Lựa chọn không hợp lệ!")

    elif choice == "6":
        if current_product is None:
            print("Chưa có sản phẩm nào được chọn!")
            continue

        print("--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
        print("1. FedEx")
        print("2. DHL")

        carrier_choice = input("Chọn đối tác vận chuyển (1-2): ")

        quantity = float(
            input("Nhập số lượng hàng hóa bàn giao: ")
        )

        if carrier_choice == "1":
            carrier = FedExCarrier()
        elif carrier_choice == "2":
            carrier = DHLCarrier()
        else:
            print("Đối tác không hợp lệ!")
            continue

        dispatch_to_carrier(
            carrier,
            current_product,
            quantity
        )

    elif choice == "7":
        print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
        break

    else:
        print("Lựa chọn không hợp lệ!")