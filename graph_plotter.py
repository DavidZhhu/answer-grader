import os
import csv
# import matplotlib.pyplot as plt

folder_list = os.listdir("output_files")
print(folder_list)
'''
file_list = []
for i in range(12):
    if f"DAY{i}" in folder_list:
        file_list.append(f"output_files/DAY{i}/report_day{i}.csv")

name_list = []
with open('output_files/DAY2/report_day2.csv', "r") as f:
    reader = csv.reader(f)
    next(reader)
    for row in reader:
        name_list.append(row[0])

score_list = [[] for _ in range(len(name_list))]
print(score_list)


for file in file_list:
    with open(file, "r") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            score_list[name_list.index(row[0])].append(float(row[2][:4]))

for list in score_list:
    while len(list) != 9:
        list.append(0)

print(score_list)

for name,scores in name_list,score_list:
    plt.plot(name,scores)

plt.show()
'''