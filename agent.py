import os
import re
import json
import time
import traceback
import pandas as pd

from dotenv import load_dotenv
load_dotenv()


LOG_PATH = os.getenv(
    "LOG_PATH",
    "run.jsonl"
)

LOG_URL = os.getenv(
    "LOG_URL",
    "http://localhost:8080/run.jsonl"
)


def log(data):

    data["time"] = time.time()

    with open(
        LOG_PATH,
        "a",
        encoding="utf-8"
    ) as f:
        f.write(
            json.dumps(data)
            + "\n"
        )



def detect_output_key(question, default):

    match = re.search(
        r'["\']([^"\']+)["\']\s*:',
        question
    )

    if match:
        return match.group(1)

    return default



def simple_solver(question):

    print(
        "SIMPLE SOLVER:",
        question
    )


    q = question.lower()


    csv_file = "uploads/sales.csv"



    # ======================
    # CSV OPERATIONS
    # ======================

    if (
        "sales" in q
        and os.path.exists(csv_file)
    ):

        try:

            df = pd.read_csv(
                csv_file
            )


            if (
                "maximum" in q
                or "max" in q
            ):

                return {
                    "max_sales":
                    float(
                        df["Sales"].max()
                    )
                }



            if (
                "average" in q
                or "mean" in q
            ):

                return {
                    "average_sales":
                    float(
                        df["Sales"].mean()
                    )
                }



            if (
                "total" in q
                or "sum" in q
            ):

                return {
                    "total_sales":
                    float(
                        df["Sales"].sum()
                    )
                }



            if (
                "minimum" in q
                or "min" in q
            ):

                return {
                    "min_sales":
                    float(
                        df["Sales"].min()
                    )
                }



            if (
                "highest" in q
                or "top" in q
            ):

                row = df.loc[
                    df["Sales"].idxmax()
                ]

                return {

                    "Name":
                    row["Name"],

                    "Sales":
                    float(
                        row["Sales"]
                    )

                }



        except Exception as e:

            log({
                "csv_error":
                str(e)
            })



    # ======================
    # NUMBER SOLVER
    # ======================


    nums = list(
        map(
            float,
            re.findall(
                r"\d+(?:\.\d+)?",
                question
            )
        )
    )


    if not nums:
        return None



    if "median" in q:

        nums.sort()

        n=len(nums)


        if n%2:

            return {
                "median":
                nums[n//2]
            }


        return {

            "median":
            (
                nums[n//2-1]
                +
                nums[n//2]
            )/2

        }



    if (
        "average" in q
        or "mean" in q
    ):

        return {

            "average":
            sum(nums)/len(nums)

        }



    if (
        "max" in q
        or "maximum" in q
    ):

        return {

            "max_value":
            max(nums)

        }



    if (
        "min" in q
        or "minimum" in q
    ):

        return {

            "min_value":
            min(nums)

        }



    if (
        "sum" in q
        or "total" in q
    ):

        return {

            "sum":
            sum(nums)

        }


    return None




async def run_agent(history):


    question = history[-1]


    answer = simple_solver(
        question
    )


    if answer:

        result = {

            "answer":
            answer,

            "log_url":
            LOG_URL

        }


        log({

            "event":
            "solver",

            "result":
            result

        })


        return json.dumps(
            result
        )



    result = {

        "answer":
        None,

        "log_url":
        LOG_URL

    }


    log({

        "event":
        "failed",

        "question":
        question

    })


    return json.dumps(
        result
    )