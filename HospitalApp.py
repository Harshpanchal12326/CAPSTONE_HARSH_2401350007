import sys

"""
Student Name: Harsh Panchal
Project: Hospital Management System
"""

# PATIENT CLASS

class Patient:
    def __init__(self, p_id, name, age, severity):
        self.id = p_id
        self.name = name
        self.age = age
        self.severity = severity

# DOCTOR SLOT

class DoctorSlot:
    def __init__(self, slot_id, start, end):
        self.slot_id = slot_id
        self.start_time = start
        self.end_time = end
        self.is_booked = False
        self.next = None

# DOCTOR SCHEDULE

class DoctorSchedule:
    def __init__(self):
        self.head = None

    def add_slot(self, slot_id, start, end):
        new_slot = DoctorSlot(slot_id, start, end)
        if self.head is None:
            self.head = new_slot
            return
        
        temp = self.head
        while temp.next:
            temp = temp.next
        temp.next = new_slot

    def show_schedule(self):
        temp = self.head
        while temp:
            status = str(temp.is_booked).lower()
            print(f"SlotID: {temp.slot_id} | {temp.start_time}-{temp.end_time} | Booked: {status}")
            temp = temp.next

    def get_next_free_slot(self):
        temp = self.head
        while temp:
            if not temp.is_booked:
                return temp
            temp = temp.next
        return None

# CIRCULAR QUEUE

class CircularQueue:
    def __init__(self, size):
        self.size = size
        self.arr = [None] * size
        self.front = -1
        self.rear = -1

    def enqueue(self, patient_id):
        if (self.rear + 1) % self.size == self.front:
            print("Queue Overflow!")
            return False
        
        if self.front == -1:
            self.front = 0
            
        self.rear = (self.rear + 1) % self.size
        self.arr[self.rear] = patient_id
        return True

    def dequeue(self):
        if self.front == -1:
            print("Queue Underflow!")
            return None
        
        val = self.arr[self.front]
        
        if self.front == self.rear:
            self.front = -1
            self.rear = -1
        else:
            self.front = (self.front + 1) % self.size
            
        return val

    def peek(self):
        if self.front == -1:
            return None
        return self.arr[self.front]

# MIN HEAP FOR EMERGENCY

class MinHeapEmergency:
    def __init__(self):
        self.heap = []

    def insert(self, p):
        self.heap.append(p)
        index = len(self.heap) - 1

        while index > 0:
            parent = (index - 1) // 2
            if self.heap[index].severity < self.heap[parent].severity:
                self.heap[index], self.heap[parent] = self.heap[parent], self.heap[index]
                index = parent
            else:
                break

    def pop(self):
        if not self.heap:
            return None

        root = self.heap[0]
        last = self.heap.pop()

        if not self.heap:
            return root

        self.heap[0] = last
        self.heapify(0)
        return root

    def heapify(self, i):
        smallest = i
        left = 2 * i + 1
        right = 2 * i + 2
        size = len(self.heap)

        if left < size and self.heap[left].severity < self.heap[smallest].severity:
            smallest = left

        if right < size and self.heap[right].severity < self.heap[smallest].severity:
            smallest = right

        if smallest != i:
            self.heap[i], self.heap[smallest] = self.heap[smallest], self.heap[i]
            self.heapify(smallest)

# HASH TABLE

class PatientHashTable:
    def __init__(self):
        self.buckets = 10
        # List of lists to simulate chained hashing
        self.table = [[] for _ in range(self.buckets)]

    def _hash(self, p_id):
        return p_id % self.buckets

    def upsert(self, p):
        idx = self._hash(p.id)
        bucket = self.table[idx]
        
        for existing in bucket:
            if existing.id == p.id:
                existing.name = p.name
                existing.age = p.age
                existing.severity = p.severity
                return
        bucket.append(p)

    def get(self, p_id):
        idx = self._hash(p_id)
        bucket = self.table[idx]
        for p in bucket:
            if p.id == p_id:
                return p
        return None

# STACK FOR UNDO

class ActionLogStack:
    def __init__(self):
        self.stack = []

    def push(self, action):
        self.stack.append(action)

    def pop(self):
        if not self.stack:
            return None
        return self.stack.pop()

# MAIN HOSPITAL SYSTEM

class HospitalSystem:
    def __init__(self):
        self.patient_table = PatientHashTable()
        self.doctor_schedule = DoctorSchedule()
        self.routine_queue = CircularQueue(10)
        self.emergency_queue = MinHeapEmergency()
        self.undo_stack = ActionLogStack()

    # Register Patient

    def register_patient(self):
        try:
            p_id = int(input("Enter Patient ID: "))
            name = input("Enter Name: ")
            age = int(input("Enter Age: "))
            
            p = Patient(p_id, name, age, 999)
            self.patient_table.upsert(p)
            
            self.undo_stack.push(f"REGISTER:{p_id}")
            print(">> Patient Registered Successfully!")
        except ValueError:
            print("Invalid input!")

    # Add Doctor Slot

    def add_doctor_slot(self):
        try:
            slot_id = int(input("Slot ID: "))
            start = input("Start time: ")
            end = input("End time: ")
            
            self.doctor_schedule.add_slot(slot_id, start, end)
            self.undo_stack.push(f"ADDSLOT:{slot_id}")
            print(">> Slot added!")
        except ValueError:
            print("Invalid input!")

    # Book Routine Appointment

    def book_routine(self):
        try:
            p_id = int(input("Patient ID: "))
            
            p = self.patient_table.get(p_id)
            if not p:
                print(">> Patient not found!")
                return

            free_slot = self.doctor_schedule.get_next_free_slot()
            if not free_slot:
                print(">> No free slots!")
                return

            free_slot.is_booked = True
            self.routine_queue.enqueue(p_id)
            
            self.undo_stack.push(f"BOOK:{p_id}")
            print(f">> Routine appointment booked for {p.name}!")
        except ValueError:
            print("Invalid input!")

    # Add Emergency

    def add_emergency(self):
        try:
            p_id = int(input("Patient ID: "))
            sev = int(input("Severity (LOW = 1, HIGH = 10): "))
            
            p = self.patient_table.get(p_id)
            if not p:
                print(">> Patient not registered!")
                return

            p.severity = sev
            self.emergency_queue.insert(p)
            
            self.undo_stack.push(f"EMERGENCY:{p_id}")
            print(">> Emergency patient added to Triage!")
        except ValueError:
            print("Invalid input!")

    # Serve Next Patient

    def serve_next(self):
        p = None
        
        # Emergency first
        em = self.emergency_queue.pop()
        if em:
            p = em
            print(f">> SERVING EMERGENCY PATIENT: {p.name}")
        else:
            p_id = self.routine_queue.dequeue()
            if p_id is not None:
                p = self.patient_table.get(p_id)
                print(f">> SERVING ROUTINE PATIENT: {p.name}")
        
        if p:
            self.undo_stack.push(f"SERVE:{p.id}")
        else:
            print(">> No patients in waiting.")

    # Undo Last Action

    def undo_last(self):
        action = self.undo_stack.pop()
        if not action:
            print(">> Nothing to undo!")
            return
        print(f">> Undoing: {action}")

    # Reports

    def show_reports(self):
        print("\n---- Doctor Schedule ----")
        self.doctor_schedule.show_schedule()
        
        print("---- Waiting Queue ----")
        peek_val = self.routine_queue.peek()
        print(f"Next routine patient ID: {peek_val}")

    # MAIN MENU

    def start(self):
        print("=========================================")
        print("   HOSPITAL MANAGEMENT SYSTEM (Python)")
        print("   Developed by: Harsh Panchal")
        print("=========================================")

        while True:
            print("\n===== SYSTEM MENU =====")
            print("1. Register Patient")
            print("2. Add Doctor Slot")
            print("3. Book Routine Appointment")
            print("4. Emergency Entry")
            print("5. Serve Next Patient")
            print("6. Undo Last Action")
            print("7. Reports")
            print("0. Exit")
            
            try:
                choice = int(input("Choose option: "))
                
                if choice == 1: self.register_patient()
                elif choice == 2: self.add_doctor_slot()
                elif choice == 3: self.book_routine()
                elif choice == 4: self.add_emergency()
                elif choice == 5: self.serve_next()
                elif choice == 6: self.undo_last()
                elif choice == 7: self.show_reports()
                elif choice == 0:
                    print("System Terminated.")
                    break
                else:
                    print("Invalid Option!")
            except ValueError:
                print("Invalid input! Please enter a number.")

# MAIN

if __name__ == "__main__":
    system = HospitalSystem()
    system.start()
