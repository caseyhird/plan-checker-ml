import heapq

class MaxPriorityQueue:
    MAX_PRIORITY = 10000

    def __init__(self):
        # Initialize an empty list to store the heap
        self._queue = []
        self._index = 0  # This will be used to break ties in priorities

    def push(self, item, priority):
        # We use a tuple where:
        # 1. The first element is the negative of the priority (to simulate max-heap behavior)
        # 2. The second element is the index to maintain stable order for items with the same priority
        # 3. The third element is the item itself
        if priority > self.MAX_PRIORITY:
            priority = self.MAX_PRIORITY
        heapq.heappush(self._queue, (-priority, self._index, item))
        self._index += 1  # Increment the index for next item

    def pop(self):
        # Pop the item with the highest priority (largest priority value)
        return heapq.heappop(self._queue)[-1]

    def is_empty(self):
        return len(self._queue) == 0

    def peek(self):
        # Return the item with the highest priority without removing it
        return self._queue[0][-1] if self._queue else None

    def size(self):
        # Return the number of items in the queue
        return len(self._queue)
