from items import ItemData, ItemStack


class Inventory:
    '''Хранит стаки предметов'''

    def __init__(self) -> None:
        self.stacks: 'list[ItemStack]' = []

    def add_stack(self, stack: ItemStack) -> None:
        if stack.amount <= 0:
            return
        for existing in self.stacks:
            if existing.item.name == stack.item.name:
                existing.amount += stack.amount
                return
        self.stacks.append(stack)

    def remove(self, item: ItemData, amount: int | float) -> bool:
        if self.count(item) < amount:
            return False
        remaining = amount
        for stack in self.stacks[:]:
            if stack.item.name != item.name:
                continue
            take = min(stack.amount, remaining)
            stack.amount -= take
            remaining -= take
            if not stack.amount:
                self.stacks.remove(stack)
            if not remaining:
                break
        return True

    def count(self, item: ItemData) -> int | float:
        return sum((s.amount for s in self.stacks if s.item.name == item.name), 0)
