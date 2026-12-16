import os

from pymongo import MongoClient
from pymongo.errors import PyMongoError


class AnimalShelter(object): 
    """ Provide CRUD operations for the MongoDB animals collection. """
    
    def __init__(self, username="aacuser", password=None):
        """
        Initialize the MongoDB connection for the animal shelter.
        
        Args:
            username (str): MongoDB authentication username.
            password (str): MongoDB authentication password.
                Uses the environment variable if not supplied.
        """
        
        # Retrieve the password securely if none is provided
        if password is None:
            password = os.environ["AAC_MONGO_PASSWORD"]
            
        # Database connection variables.
        HOST = "localhost"
        PORT = 27017
        DB = "aac"
        COL = "animals"
        
        # Initialize the MongoDB connection.
        self.client = MongoClient(
            host=HOST,
            port=PORT,
            username=username,
            password=password,
            authSource="admin",
            serverSelectionTimeoutMS=5000
        )
        
        # Verify the database connection.
        self.client.admin.command("ping")
        
        # Initialize the database and collection.
        self.database = self.client[DB]
        self.collection = self.database[COL]
            
    def create(self, data):
        """
        Insert a new animal document into the MongoDB animal collection. 
        
        Validates that the input contains a non-empty dictionary 
        before attempting to insert the document. Exception handling 
        prevents database errors from interrupting program execution.
        
        Args:
            data (dict): Key/value pairs representing an animal record.
            
        Returns:
            bool: True if the document is inserted successfully;
                  False if validation or insertion fails.
        """
        
        # Verify that input is a non-empty dictionary.
        if not isinstance(data, dict) or not data:
            return False
        
        try:
            # Insert the document into the animals collection.
            result = self.collection.insert_one(data)
            
            # Return True if MongoDB assigned an ID.
            return result.inserted_id is not None
        
        except PyMongoError as error:
            # Display error and indicate an unsuccessful insert.
            print(f"Error creating document: {error}")
            return False

    def read(self, query):
        """
        Retrieve animal documents from the MongoDB animals collection.
        
        Uses the MongoDB find() method to locate documents matching 
        the supplied query. Converts the resulting cursor into a list 
        so other Python scripts can access the retrieved records.
        
        Args:
            query (dict): Key/value pairs used to filter the animal records.
            
        Returns:
            list: Documents matching the query, or an empty list 
                if no matches are found or an error occurs.
        """
        
        # Verify that the query is a dictionary.
        if not isinstance(query, dict):
            return []
        
        try:
            # Find all the documents matching the supplied query.
            cursor = self.collection.find(query)
        
            # Convert the MongoDB cursor into a Python list.
            return list(cursor)
        
        except PyMongoError as error:
            # Display the error and return an empty list.
            print(f"Error reading documents: {error}")
            return []
    
    def update(self, query, new_values):
        """
        Update documents matching the specified query.
        
        Args:
            query (dict): Criteria used to locate documents.
            new_values (dict): Fields and values to update.
            
        Returns: 
            int: Number of documents modified.
        """
        # Validate the query and update the data.
        if not isinstance(query, dict) or not query:
            return 0
        
        if not isinstance(new_values, dict) or not new_values:
            return 0
        
        try:
            result = self.collection.update_many(
                query,
                {"$set": new_values}
            )
            return result.modified_count
        
        except PyMongoError as error:
            print(f"Error updating documents: {error}")
            return 0
        
    def delete(self, query):
        """
        Delete documents matching the specified query.
        
        Args:
            query (dict): Criteria used to locate documents.
        
        Returns:
            int: Number of documents that are deleted.
        """
        # Validate the query.
        if not isinstance(query, dict) or not query:
            return 0
        
        try:
            result = self.collection.delete_many(query)
            return result.deleted_count
        
        except PyMongoError as error:
            print(f"Error deleting documents: {error}")
            return 0
         