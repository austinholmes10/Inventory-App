from db import query, db_cursor, parts_below_threshold

class Part:
    def __init__(self, name="", part_id=None, qty=0, threshold=0, price=0.0):
        self.name = name
        self.part_id = part_id
        self.qty = qty
        self.threshold = threshold
        self.price = price
    
    @classmethod
    def part_by_name(cls, name):
        row = query("SELECT * FROM parts WHERE name = ?", (name,), one = True)
        if row:
            return cls(name = row["name"], part_id = row["part_id"], qty = row["qty_stock"], threshold = row["threshold"], price = row["price"])
        return None
    
    @classmethod
    def part_by_id(cls, part_id):
        row = query("SELECT * FROM Parts WHERE part_id = ?", (part_id,), one=True)
        if row:
            return cls(name = row["name"], part_id = row["part_id"], qty = row["qty_stock"], threshold = row["threshold"], price = row["price"])
        return None
    
    @staticmethod
    def part_stock(part_id):
        row = query("SELECT * FROM Parts WHERE part_id = ?", (part_id,), one = True)
        return row["qty_stock"]
    
    def update_stock(self, delta, cur = None): # this function allows us to pass in a cursor to the function so we can handle everything in on transaction. If we don't pass one in, db_cursor() is automatically used
        if cur is None:
            with db_cursor() as local_cur:
                self._do_update(local_cur, delta)
        else:
            self._do_update(cur, delta)
        
    def _do_update(self, cur, delta):
        cur.execute("SELECT qty_stock FROM Parts WHERE part_id = ?", (self.part_id,))
        current_qty = cur.fetchone()[0]
        new_qty = current_qty + delta
        self.qty = new_qty
        print(f"Updating part_id {self.part_id}: delta {delta}")
        cur.execute("UPDATE Parts SET qty_stock = ? WHERE part_id = ?", (new_qty, self.part_id))
        
        if self.qty<self.threshold:
            self.alert_low_stock()
            
    def alert_low_stock(self):
        print(f"{self.name} part has fallen below threshold of {self.threshold}, please order more. Current quantity: {self.qty}")
        
class PartOrder:
    def __init__(self, name="", part_id = None, add_qty = 0):
        self.name = name
        self.part_id = part_id
        self.add_qty = add_qty
    
    def apply_parts(self):
        part = Part.part_by_id(self.part_id)
        if not part:
            raise ValueError(f"No part found with id {self.part_id}")
        return part.update_stock(self.add_qty)

class ProductOrder:
    def __init__(self, product_name = None, variant_id = None, plug_type = None, finish_name = None, qty = 0, date = None, invoice = ""):
        self.product_name = product_name
        self.variant_id= variant_id
        self.plug_type = plug_type
        self.finish_name = finish_name
        self.qty = qty
        self.date = date
        self.invoice = invoice
    
    
    def get_variant_id(self):
        #Joins all the tables where they overlap on the condition of the names matching the names provided)
        row = query('''SELECT pv.variant_id
                   FROM ProductVariants pv
                   JOIN Products p ON p.product_id = pv.product_id
                   JOIN Finishes f ON f.finish_id = pv.finish_id
                   JOIN PlugTypes pt ON pt.plug_id = pv.plug_id 
                   WHERE p.name = ? AND f.name = ? AND pt.name = ? ''', 
                   (self.product_name, self.finish_name, self.plug_type), one=True)
        if row:
            self.variant_id = row["variant_id"]
            return self.variant_id
        
        return None
    
    def apply(self):
        if not self.variant_id:
            self.variant_id = self.get_variant_id()
            if not self.variant_id:
                raise ValueError("No such variant found")
                
        rows = query('SELECT * FROM VariantParts WHERE variant_id = ?', (self.variant_id,))
        if not rows:
                raise ValueError("Product not found")
        try:
            with db_cursor() as cur:
                for row in rows:
                    part_id = row["part_id"]
                    part_qty = row["qty_required"]
                    update_qty = -1*part_qty*self.qty
                    print(f"The required quantity is {part_qty}")
                    part = Part.part_by_id(part_id)
                    part.update_stock(update_qty, cur)
            
        except Exception as e:
            print(f"Error message: {e}")
            raise
        
       
                   
        
        
            