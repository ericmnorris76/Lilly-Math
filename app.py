# app.py
from flask import Flask, render_template, request, jsonify
from fraction_engine import simplify_expression
from word_problems import solve_word_problem

app = Flask(__name__)


@app.get("/")
def index():
    return render_template("simplifier.html")


@app.post("/simplify")
def simplify():
    data = request.get_json(force=True) or {}
    expr = (data.get("expression") or "").strip()
    if not expr:
        return jsonify({"error": "Enter an expression, e.g. 4 5/9 + 4 4/9"}), 400
    try:
        result = simplify_expression(expr)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.post("/solve-word")
def solve_word():
    data = request.get_json(force=True) or {}
    problem = (data.get("problem") or "").strip()
    if not problem:
        return jsonify({"error": "Enter a word problem to solve."}), 400
    try:
        result = solve_word_problem(problem)
        if "error" in result and "explanation" not in result:
            return jsonify(result), 400
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400
