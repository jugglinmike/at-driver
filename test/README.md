# AT Driver Conformance Test Suite

A collection of tests which verify whether a given implementation of an AT
Driver server conforms with the AT Driver specification. These tests are
written using HTML and JavaScript. They are interpreted by a Python-based
test-runner (which is also defined in this directory) using a web browser.

## Instructions for Executing the Tests

### Requirements

- Python 3
- the Firefox web browser

### Setup

Run the following command from a terminal in this directory:

    $ python -m pip install -r requirements.txt

### Execution

To run the conformance test suite against some implementation of an AT Driver
server:

1. Start the AT Driver server of choice, and note the address on which it is
   listening (e.g. `127.0.0.1:1234`).
2. Run the following command from a terminal in this directory:

       $ ./runner/run.py --at-driver-host ADDRESS tests/*

   ...where `ADDRESS` is the address noted in step 1.

This command will run all test files located in the `tests/` directory and
report the results on the terminal's standard output stream. It will provide
the exit code `0` if all tests pass, and it will provide the exit code `1` if
any test fails.

Use the following command to learn more about the runner and its capabilities:

    $ ./runner/run.py --help

## System Description

- `tests/` - the HTML and JavaScript used to define the conformance tests.
  These files include:
  - user-interfaces for validating behavior
  - instructions for automating the AT
  - assertions for the expected behavior of the AT
- `harness/` - utility code for use by the tests in the web context, including:
  - a basic testing framework (functions like `test`, and `assert`)
  - a minimal API for communicating with the AT Driver server under test (e.g.
    `atDriver.send`).
- `runner/` - Python code that executes the tests by initializing a web
  browser, navigating to each test, collecting the results of each test, and
  reporting the results

## Reference Implementation

The `runner/` directory includes a reference implementation of an AT Driver
server. **This is not a usable assistive technology in its own right.**
Instead, it is maintained as a tool to verify the validity of the tests
themselves. Rather than defining an authentic standalone assistive technology,
this implementation observes the conformance test environment directly and
simulates AT behavior using this priviledged information.

To run all of the tests against the reference implementation, use the following
command:

    $ ./runner/run.py --at-driver-host reference-implementation tests/*
