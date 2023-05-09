#!/bin/bash

streamlit run ./main.py &
pid1=$!

streamlit run ./icarus.py &
pid2=$!

trap "kill -2 $pid1 $pid2" SIGINT

wait $pid1 $pid2
