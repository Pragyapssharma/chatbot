# This file contains your custom actions which can be used to run
# custom Python code.
#
# See this guide on how to implement these actions:
# https://rasa.com/docs/rasa/custom-actions

from typing import Any, Text, Dict, List
import collections

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher

import psycopg2
import random
import os
from fuzzywuzzy import process


class QueryResourceType(Action):

    def name(self) -> Text:
        return "query_resource_type"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        """
        Runs a query using only the type column, fuzzy matching against the
        resource_type slot. Outputs an utterance to the user with the relevant
        information for one of the returned rows.
        """
        conn = DbQueryingMethods.create_connection()

        slot_value = tracker.get_slot("resource_type")
        resource_topic = tracker.get_slot("resource_topic")
        slot_name = "Type"

        # Debugging print statements
        print(f"Slot Value (Resource Type): {slot_value}")
        print(f"Resource Topic: {resource_topic}")

        # Adding fuzzy matching
        slot_value = DbQueryingMethods.get_closest_value(conn=conn,
                                                         slot_name=slot_name, slot_value=slot_value)[0]

        print(f"Fuzzy matched Resource Type: {slot_value}")

        get_query_results = DbQueryingMethods.select_by_slot(conn=conn,
                                                             slot_name=slot_name, slot_value=slot_value)

        print(f"Query Results: {get_query_results}")

        return_text = DbQueryingMethods.rows_info_as_text(get_query_results)
        dispatcher.utter_message(text=str(return_text))
        # Example logic
        if slot_value == "book" and resource_topic == "ml":
            dispatcher.utter_message(text="You can try 'Hands-On Machine Learning with Scikit-Learn and TensorFlow'.")
        elif slot_value == "course" and resource_topic == "nlp":
            dispatcher.utter_message(text="Check out 'DeepLearning.AI’s NLP Specialization' on Coursera.")
        else:
            dispatcher.utter_message(text="Let me look that up for you.")

        return []


class QueryResource(Action):

    def name(self) -> Text:
        return "query_resource"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:
        """
        Runs a query using both the topic & type columns (fuzzy matching against the
        relevant slots). Finds a match for both if possible, otherwise a match for the
        type only, topic only in that order. Output is an utterance directly to the
        user with a randomly selected matching row.
        """
        conn = DbQueryingMethods.create_connection()

        # Retrieve the slot values
        resource_type = tracker.get_slot("resource_type")
        resource_topic = tracker.get_slot("resource_topic")

        # Print the slot values for debugging
        print(f"Resource Type: {resource_type}")
        print(f"Resource Topic: {resource_topic}")

        # Check if either resource_type or resource_topic is None or empty
        if not resource_type:
            dispatcher.utter_message(text="What type of resource are you looking for? (book, course, or video)")
            return []

        if not resource_topic:
            dispatcher.utter_message(text="What topic are you interested in? (e.g., ML, NLP)")
            return []

        # Get matching entries for resource type
        resource_type_value = tracker.get_slot("resource_type")
        if resource_type_value is None:
            resource_type_value = " "
        resource_type_name = "Type"
        resource_type_value = DbQueryingMethods.get_closest_value(conn=conn,
                                                                  slot_name=resource_type_name,
                                                                  slot_value=resource_type_value)[0]
        query_results_type = DbQueryingMethods.select_by_slot(conn=conn,
                                                              slot_name=resource_type_name,
                                                              slot_value=resource_type_value)

        # Get matching entries for resource type
        resource_type_value = resource_type if resource_type else ""
        resource_type_value = DbQueryingMethods.get_closest_value(conn=conn,
                                                                  slot_name="Type",
                                                                  slot_value=resource_type_value)[0]
        query_results_type = DbQueryingMethods.select_by_slot(conn=conn,
                                                              slot_name="Type",
                                                              slot_value=resource_type_value)

        # Get matching for resource topic
        resource_topic_value = resource_topic if resource_topic else ""
        resource_topic_value = DbQueryingMethods.get_closest_value(conn=conn,
                                                                   slot_name="Topic",
                                                                   slot_value=resource_topic_value)[0]
        query_results_topic = DbQueryingMethods.select_by_slot(conn=conn,
                                                               slot_name="Topic",
                                                               slot_value=resource_topic_value)

        # Intersection of two queries
        topic_set = collections.Counter(query_results_topic)
        type_set = collections.Counter(query_results_type)

        query_results_overlap = list((topic_set & type_set).elements())

        # Apology for not having the right info
        apology = "I couldn't find exactly what you wanted, but you might like this."

        # Return info for both, or topic match or type match or nothing
        if len(query_results_overlap) == 0:
            return_text = "I couldn’t find any resources that match your exact request. Could you try another type or topic?"
        elif len(query_results_overlap) > 0:
            return_text = DbQueryingMethods.rows_info_as_text(query_results_overlap)
        elif len(list(query_results_topic)) > 0:
            return_text = apology + DbQueryingMethods.rows_info_as_text(query_results_topic)
        elif len(list(query_results_type)) > 0:
            return_text = apology + DbQueryingMethods.rows_info_as_text(query_results_type)
        else:
            return_text = DbQueryingMethods.rows_info_as_text(query_results_overlap)

        print(f"Final Response: {return_text}")

        # Print results for user
        dispatcher.utter_message(text=str(return_text))

        return []


class DbQueryingMethods:
    @staticmethod
    def create_connection():
        """
        Create a database connection to the PostgreSQL database    password="Postgres@123",  in cmd run set DB_PASSWORD=Postgres@123
        :return: Connection object or None
        """

        try:
            conn = psycopg2.connect(
                dbname="chatbot",
                user="postgres",
                password=os.environ.get("DB_PASSWORD"),
                host="localhost",
                port="5432"
            )

            print("Database connection established.")
            return conn
        except Exception as e:
            print(f"Database connection error: {e}")

        return None

    @staticmethod
    def get_closest_value(conn, slot_name, slot_value):
        """ Given a database column & text input, find the closest
        match for the input in the column.
        """
        # Get a list of all distinct values from our target column
        fuzzy_match_cur = conn.cursor()
        fuzzy_match_cur.execute(f"""SELECT DISTINCT {slot_name} 
                                FROM eduresources""")
        column_values = [item[0] for item in fuzzy_match_cur.fetchall()]

        # Debugging the list of values from the database
        print(f"Available {slot_name} values: {column_values}")

        top_match = process.extractOne(slot_value, column_values)
        print(f"Fuzzy match result: {top_match}")  # Debugging the match result

        top_match = process.extractOne(slot_value, column_values)
        if top_match[1] > 80:  # Only accept matches above 80% similarity
            return (top_match[0],)
        return (None,)


    @staticmethod
    def select_by_slot(conn, slot_name, slot_value):
        """
        Query all rows in the tasks table
        :param conn: the Connection object
        :return:
        """
        cur = conn.cursor()
        cur.execute(f'''SELECT * FROM eduresources
                    WHERE {slot_name}=%s''', (slot_value,))

        # Return an array
        rows = cur.fetchall()

        return rows

    @staticmethod
    def rows_info_as_text(rows):
        """
        Return one of the rows (randomly selected) passed in
        as a human-readable text. If there are no rows, returns
        text to that effect.
        """
        if len(list(rows)) < 1:
            return "There are no resources matching your query."

        response_texts = []
        for row in random.sample(rows, min(3, len(rows))):
            response_texts.append(
                f"🔹 *{row[1]}* ({row[4]}) by {row[2]}\n🔗 [View Resource]({row[3]})"
            )
        return "\n\n".join(response_texts)
