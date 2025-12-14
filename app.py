import heapq
from collections import deque
import time
import random
import string

class TrieNode:
    __slots__ = ('children', 'is_end', 'frequency')
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.frequency = 0

class Trie:
    def __init__(self):
        self.root = TrieNode()
    
    def insert(self, word, freq=1):
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.frequency += freq
    
    def search(self, word):
        node = self.root
        for char in word:
            if char not in node.children:
                return False
            node = node.children[char]
        return node.is_end
    
    def _dfs(self, node, prefix, heap, limit):
        if node.is_end:
            heapq.heappush(heap, (node.frequency, prefix))
            if len(heap) > limit:
                heapq.heappop(heap)
        for char, child_node in node.children.items():
            self._dfs(child_node, prefix + char, heap, limit)
    
    def autocomplete(self, prefix, limit=5):
        node = self.root
        for char in prefix:
            if char not in node.children:
                return []
            node = node.children[char]
        
        heap = []
        self._dfs(node, prefix, heap, limit)
        
        result = []
        while heap:
            result.append(heapq.heappop(heap)[1])
        return result[::-1]
    
    def delete(self, word):
        nodes = []
        node = self.root
        for char in word:
            if char not in node.children:
                return False
            nodes.append((char, node))
            node = node.children[char]
        
        if not node.is_end:
            return False
        
        node.is_end = False
        node.frequency = 0
        
        for i in range(len(nodes)-1, -1, -1):
            char, parent_node = nodes[i]
            current_node = parent_node.children[char]
            if not current_node.children and not current_node.is_end:
                del parent_node.children[char]
            else:
                break
        return True

class PriorityQueue:
    def __init__(self):
        self.vip_queue = deque()
        self.normal_queue = deque()
    
    def enqueue(self, request, priority):
        if priority == 1:
            self.vip_queue.append(request)
        else:
            self.normal_queue.append(request)
    
    def dequeue(self):
        if self.vip_queue:
            return self.vip_queue.popleft()
        if self.normal_queue:
            return self.normal_queue.popleft()
        return None
    
    def is_empty(self):
        return not (self.vip_queue or self.normal_queue)

class SearchSystem:
    def __init__(self):
        self.trie = Trie()
        self.queue = PriorityQueue()
    
    def load_data(self, data):
        for item in data:
            if '=' in item:
                parts = item.split('=')
                word = parts[0].strip()
                try:
                    freq = int(parts[1].strip())
                    self.trie.insert(word, freq)
                except:
                    self.trie.insert(word)
            else:
                self.trie.insert(item.strip())
    
    def add_request(self, prefix, priority):
        self.queue.enqueue(prefix, priority)
    
    def process_requests(self):
        results = []
        while not self.queue.is_empty():
            prefix = self.queue.dequeue()
            if prefix:
                suggestions = self.trie.autocomplete(prefix)
                results.append((prefix, suggestions))
        return results
    
    def delete_word(self, word, priority):
        self.queue.enqueue(('delete', word), priority)
    
    def process_with_deletions(self):
        results = []
        while not self.queue.is_empty():
            request = self.queue.dequeue()
            if isinstance(request, tuple) and request[0] == 'delete':
                self.trie.delete(request[1])
            else:
                suggestions = self.trie.autocomplete(request)
                results.append((request, suggestions))
        return results

def benchmark(system, num_requests=10000):
    prefixes = [''.join(random.choices(string.ascii_lowercase, k=random.randint(1, 3))) for _ in range(100)]
    priorities = [0, 1]
    
    start = time.time()
    
    for _ in range(num_requests):
        prefix = random.choice(prefixes)
        priority = random.choice(priorities)
        system.add_request(prefix, priority)
    
    system.process_requests()
    
    end = time.time()
    return end - start

if __name__ == "__main__":
    system = SearchSystem()
    
    words_data = [
        "apple=10", "application=5", "banana=3", "book=8",
        "binary=1", "bee=7", "bat=4", "ball=2"
    ]
    
    system.load_data(words_data)
    
    system.add_request("app", 1)
    system.add_request("b", 0)
    
    results = system.process_requests()
    for prefix, suggestions in results:
        print(f"Prefix: {prefix} -> {suggestions}")
    
    system.delete_word("book", 1)
    system.add_request("b", 0)
    
    results = system.process_with_deletions()
    for prefix, suggestions in results:
        print(f"After deletion - Prefix: {prefix} -> {suggestions}")
    
    elapsed = benchmark(system, 10000)
    print(f"Время обработки 10000 запросов: {elapsed:.4f} сек")