import streamlit as st
from models import Part, PartOrder, ProductOrder
from db import db_cursor, query, parts_below_threshold
import pandas as pd

st.title("Inventory Tracker")
product_list = ["Small Oo Lamp", "Medium Oo Lamp", "Large Oo Lamp", "Floor Lamp", "Medium Camel Lamp", "Large Camel Lamp", "Mini Sconce", "Regular Sconce"]
order_input, low_inventory, input_parts = st.tabs(["Order Input Form", "Low Inventory Parts", "Input New Parts"])
with order_input:
    st.write("Input Order Details Here:")
    with st.form(key = "order_form"):
        my_product = {"product":"", "finish":"", "plug_type":"", "qty":"", "invoice_number":"", "date":""}
        my_product["product"] = st.selectbox("Product:", product_list, index = None)
        my_product["finish"] = st.selectbox("Finish Type:", ["Brass", "Copper", "Nickel"], index = None)
        my_product["plug_type"] = st.selectbox("Plug Type:", ["Type A", "Type B", "Type C", "Type G", "No Plug"])
        my_product["qty"] = st.number_input("Enter Quantity:", min_value  = 1, step = 1)
        my_product["invoice_number"] = st.text_input("Enter Invoice Number:")
        my_product["date"] = st.date_input("Enter Order Date:")
        s = pd.Series(my_product)
        submit_button = st.form_submit_button()
        order = ProductOrder()
        order.product_name = my_product["product"]
        order.plug_type = my_product["plug_type"]
        order.finish_name = my_product["finish"]
        order.qty = my_product["qty"]

        if submit_button:
            with db_cursor() as cur:
                cur.execute("INSERT INTO OrderLog (product, finish, plugtype, qty, invoice_number, order_date) VALUES (?, ?, ?, ?, ?, ?)", (my_product["product"], my_product["finish"], my_product["plug_type"], my_product["qty"], my_product["invoice_number"], my_product["date"]))
            order.get_variant_id()
            order.apply()
            st.success("Order Submitted:")
            st.dataframe(s)
            
with low_inventory:
    st.write("Check to see which parts are low in stock:")
    button = st.button("Run Inventory Check")
    if button:
        data = query("SELECT * FROM Parts WHERE qty_stock <= threshold")
        print(data)
        low_df = pd.DataFrame(data)
        low_df = low_df.rename(columns = {0:"Part ID", 1:"Quantity In Stock",2: "Threshold", 3: "Part Name", 4: "Price Per Unit"}).drop(columns = ["Part ID", "Threshold"])
        st.dataframe(low_df)
    
parts = ["Brass E12 Threaded Socket",
        "Nickel E12 Threaded Socket",
        "Brass E12 Candelabra Socket",
        "Copper E12 Candelabra Socket",
        "Nickel E12 Candelabra Socket",
        "Brass E26 Uno",
        "Copper E26 Uno",
        "Nickel E26 Uno",
        "Brass 5 in. Backplate",
        "Copper 5 in. Backplate",
        "Nickel 5 in. Backplate",
        "Tala E12",
        "Tala E26",
        "US Sconce Dimmer",
        "US Lamp Dimmer",
        "Brass Necks",
        "Copper Necks",
        "Nickel Necks",
        "Brass Dimmer Knobs",
        "Copper Dimmer Knobs",
        "Nickel Dimmer Knobs",
        "Small Brass Dishes",
        "Small Copper Dishes",
        "Small Nickel Dishes",
        "Medium Brass Dishes",
        "Medium Copper Dishes",
        "Medium Nickel Dishes",
        "Large Brass Dishes",
        "Large Copper Dishes",
        "Large Nickel Dishes",
        "Ungrounded Lamp Cord 8 ft Lengths",
        "Mini Sconce Cord 8 ft Lengths",
        "Type A Plugs",
        "Type B Plugs",
        "Type C Plugs",
        "Type G Plugs",
        "240v Dimmer",
        "Small Brass Harp",
        "Small Copper Harp",
        "Medium Brass Harp",
        "Medium Copper Harp",
        "Large Brass Harp",
        "Large Copper Harp",
        "Long Brass Neck",
        "Long Copper Neck",
        "Small Brass Finial",
        "Grounded Lamp Cord 8 ft Lengths",
        "Small Copper Finial"
        ]
with input_parts:
    st.write("Update stock quantities by part:")
    with st.form(key = "input_parts_form"):
        part = st.selectbox("Part Name:", parts, index = None)
        update_qty = st.number_input("Input Amount to Add to Inventory:", min_value = 1, step = 1)
        
        
        submit_button = st.form_submit_button()
        
        if submit_button:
            my_part = Part.part_by_name(part)
            my_part.update_stock(update_qty)
            st.success("Part Inventory Updated")