class HistoryManager:
    def __init__(self, max_undo=10):
        self.undo_stack = []
        self.redo_stack = []
        self.max_undo = max_undo

    def push(self, image):
        if image is not None:
            if len(self.undo_stack) >= self.max_undo:
                self.undo_stack.pop(0)
            self.undo_stack.append(image.copy())
            self.redo_stack.clear()

    def undo(self, current_image):
        if len(self.undo_stack) < 2:
            return current_image
        self.redo_stack.append(self.undo_stack.pop())
        return self.undo_stack[-1].copy()

    def redo(self, current_image):
        if not self.redo_stack:
            return current_image
        next_image = self.redo_stack.pop()
        self.undo_stack.append(next_image.copy())
        return next_image.copy()

    def can_undo(self):
        return len(self.undo_stack) > 1

    def can_redo(self):
        return len(self.redo_stack) > 0