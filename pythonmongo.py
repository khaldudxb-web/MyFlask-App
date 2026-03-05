from pymongo import MongoClient
client = MongoClient("mongodb+srv://khaldudxb_db_user:5zWzdlnZYrOJnXLe@mongodbcluster.clyqmaj.mongodb.net/")
print("Connection Successful")

db = client["sample_mflix"]
print("connected to database")

students = db["students"]

# iterate over the cursor to print each matching document
for student in students.find({"name":"Khalid"}):
    print(student)

print(students.find({"name":"Khalid"}))

#inserting the data
# data = {
#     'name':"Ram",
#     'age':30,
#     'course':'AI'
# }

# result = students.insert_one(data)
# print(result)