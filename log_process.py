# importing the required modules
from flask import Flask, render_template, request, send_file
import subprocess
import os
import numpy as np
import matplotlib
matplotlib.use('Agg') 
from matplotlib import pyplot as plt
from matplotlib import dates as md
import pandas as pd

#folder to store the .log file the user uploads
upload_folder="uploads"
#folder where the output .csv files will be stored
output_folder = "outputs"
# folder where files used for backend will be stored
temp_folder = "temporary"
# to initialize output_path as a global variable
output_path=None

app = Flask(__name__)

# open log_upload.html webpage
@app.route("/")
def index() :
    return render_template('log_upload.html')

# when user uploads the file
@app.route("/upload", methods=["POST"])
def upload() :

    # storing the .log file user uploaded in variable 'file'
    logfile = request.files.get('logfile')
    global base_name
    filename = logfile.filename
    base_name, extension = os.path.splitext(filename)

    # saving the file in the uploads folder
    path_to_save=os.path.join(upload_folder,"file.log")
    logfile.save(path_to_save)
    
    # running bash script log_process.sh on the uploaded file
    result = subprocess.run(
        ["bash", "log_process.sh"],
        capture_output=True,
        text=True
    )

    if result.returncode == 1 :
        return render_template('log_upload.html', msg = "log file format incorrect")
    
    # saving the resultant .csv file in the outputs folder
    global output_path
    output_path = os.path.join(output_folder, "file.csv")

    # reading the .csv file to generate the table and pass it to csv_display.html
    with open(output_path, "r") as f :
        content=f.read()
    return render_template("csv_display.html", csv_content=content)

# to download the Apache csv file
@app.route("/download")
def download_file () :
    output_path = os.path.join('outputs', 'file.csv')
    name = base_name + ".csv"
    return send_file(output_path, as_attachment=True, download_name=name)

# to download the Android csv file
@app.route("/download_andr")
def download_file_andr () :
    output_path = os.path.join('outputs', 'android.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + ".csv"
    return send_file(output_path, as_attachment=True, download_name=name)

# to download the Sys csv file
@app.route("/download_sys")
def download_file_sys () :
    output_path = os.path.join('outputs', 'sys.csv')
    sys_name, ext = os.path.split(output_path)
    name = sys_name + ".csv"
    return send_file(output_path, as_attachment=True, download_name=name)

# to create the pre-defined plots
@app.route("/graphs")
def graphs() :

    # initializing variables for all 3 pre-defined graphs
    timestamps = []
    notice = 0
    error = 0
    occurences = np.array([0,0,0,0,0,0])

    # counting occurences of notice, error and event-id's. also changing format of timestamps
    file_path = os.path.join('outputs', 'file.csv')
    with open(file_path, "r") as file:
        for idx, line in enumerate(file) :
            if idx == 0 :
                continue
            row = line.strip()
            fields = row.split(',')

            timestamps.append(fields[1])
            level = fields[2]
            event = fields[4]
            if level == "notice" :
                notice += 1
            else :
                error += 1
            
            if event == "E1":
                occurences[0] += 1
            elif event == "E2" :
                occurences[1] += 1
            elif event == "E3" :
                occurences[2] += 1
            elif event == "E4" :
                occurences[3] += 1
            elif event == "E5" :
                occurences[4] += 1
            elif event == "E6" :
                occurences[5] += 1
        
        # converting dates to numerical format
        global times
        times = md.datestr2num(timestamps)
            
        event_occ = {}

        # counting number of events each second
        for t in times :
            if t in event_occ :
                event_occ[t] += 1
            else :
                event_occ[t] = 1
        dates = np.array(list(event_occ.keys()))
        occ = np.array(list(event_occ.values()))

        plt.clf()
        plt.plot(dates, occ)
        plt.show()
        plt.savefig('static/graph1')
        plt.clf()

        perc = np.array([notice, error])
        perclab = ["notice", "error"]
        plt.pie(perc, labels=perclab)
        plt.savefig('static/graph2')
        plt.clf()

        x = np.array(["E1", "E2", "E3", "E4", "E5", "E6"])
        plt.bar(x, occurences, width=0.5)
        plt.savefig('static/graph3') 
        plt.clf()
        plt.close('all')     

    return render_template("graphs_plots.html")

# downloading graph1.png
@app.route("/graph1")
def download_g1 () :
    path = os.path.join('static', 'graph1.png')
    name = base_name + "_eventsvstime.png"
    return send_file(path, as_attachment=True, download_name=name)

# downloading graph2.png
@app.route("/graph2")
def download_g2 () :
    path = os.path.join('static', 'graph2.png')
    name = base_name + "_level.png"
    return send_file(path, as_attachment=True, download_name=name)

# downloading graph3.png
@app.route("/graph3")
def download_g3 () :
    path = os.path.join('static', 'graph3.png')
    name = base_name + "_eventbar.png"
    return send_file(path, as_attachment=True, download_name=name)

# filtering the csv file based on dates
@app.route("/filter_for_csv", methods=["POST"])
def filter() :
    # taking in the variables from the html input
    start = request.form.get('start')
    end = request.form.get('end')
    # setting default values
    min= "1970-01-01T00:00"
    max= "2050-12-31T11:59"
    if start == "" :
        start = min
    if end == "" :
        end = max
    # changing the format
    start = md.datestr2num(start)
    end = md.datestr2num(end)

    if start >= end :
        return "please enter valid dates"
    
    # storing the copy.csv in temporary folder
    copy_path = os.path.join(temp_folder,'copy.csv')

    # capturing the path for file.csv
    output_path = os.path.join('outputs','file.csv')

    # creating a copy of the .csv file to modify date format
    with open(output_path, "r") as original :
        with open(copy_path, "w") as copy :
            for idx, line in enumerate(original) :
                if idx == 0 :
                    copy.write(line)
                    continue
                row = line.strip()
                fields=row.split(',')
                fields[1] = str(md.datestr2num(fields[1]))
                modified_line = ",".join(fields) + "\n"
                copy.write(modified_line)

    # passing the values to bash script through temp.txt folder
    temp_path = os.path.join(temp_folder, 'temp.txt')
    with open (temp_path, "w") as file:
        file.write(f"start={start}\n")
        file.write(f"end={end}\n")

    # running filter.sh script
    subprocess.run(
    ["bash", "filter.sh"],
    )

    # change all dates back to date format
    # read the filtered data
    filter_path = os.path.join('outputs', 'filter_c.csv')
    with open(filter_path, "r") as file:
        lines = file.readlines()

    # write the corrected data back
    with open(filter_path, "w") as file:
        for idx, line in enumerate(lines):
            if idx == 0:
                file.write(line)  # write the header unchanged
                continue
            row = line.strip()
            fields = row.split(',')
            fields[1] = (md.num2date(float(fields[1]))).strftime("%a %b %d %H:%M:%S %Y")
            modified_line = ",".join(fields) + "\n"
            file.write(modified_line)

    # now give option to download this file too
    filtered_path = os.path.join('outputs', 'filter_c.csv')
    name = base_name + "_filtered.csv"
    return send_file(filtered_path, as_attachment=True, download_name=name)

# filtering the data based on timestamps for the generated plots
@app.route("/filter_for_graphs", methods=["POST"])
def filter_graph() :
    # initializing variables
    start = request.form.get('start')
    end = request.form.get('end')
    min= "1970-01-01T00:00"
    max= "2050-12-31T11:59"
    if start == "" :
        start = min
    if end == "" :
        end = max
    start = md.datestr2num(start)
    end = md.datestr2num(end)

    # checking date validity
    if start >= end :
        return "please enter valid dates"

    # creating a temporary copy of the csv to not modify the original file and making the dates numerical format
    file_path = os.path.join('outputs', 'file.csv')
    copy_path = os.path.join('temporary', 'copy.csv')
    with open(file_path, "r") as original :
        with open(copy_path, "w") as copy :
            for idx, line in enumerate(original) :
                if idx == 0 :
                    copy.write(line)
                    continue
                row = line.strip()
                fields=row.split(',')
                fields[1] = str(md.datestr2num(fields[1]))
                modified_line = ",".join(fields) + "\n"
                copy.write(modified_line)

    # passing the variables to a bash script through another temporary file
    temp_path = os.path.join('temporary', 'temp.txt')
    with open (temp_path, "w") as file:
        file.write(f"start={start}\n")
        file.write(f"end={end}\n")

    subprocess.run(
    ["bash", "filter.sh"],
    )

    # change all dates back to date format
    # First read the filtered data
    filter_path = os.path.join('outputs', 'filter_c.csv')
    with open(filter_path, "r") as file:
        lines = file.readlines()

    # Now write the corrected data back
    with open(filter_path, "w") as file:
        for idx, line in enumerate(lines):
            if idx == 0:
                file.write(line)  # write the header unchanged
                continue
            row = line.strip()
            fields = row.split(',')
            fields[1] = (md.num2date(float(fields[1]))).strftime("%a %b %d %H:%M:%S %Y")
            modified_line = ",".join(fields) + "\n"
            file.write(modified_line)

    # graphs for the filtered path
    # copied the code from above routes
    timestamps = []
    notice = 0
    error = 0
    occurences = np.array([0,0,0,0,0,0])
    with open(filter_path, "r") as file:
        for idx, line in enumerate(file) :
            if idx == 0 :
                continue
            row = line.strip()
            fields = row.split(',')

            timestamps.append(fields[1])
            level = fields[2]
            event = fields[4]
            if level == "notice" :
                notice += 1
            else :
                error += 1
            
            if event == "E1":
                occurences[0] += 1
            elif event == "E2" :
                occurences[1] += 1
            elif event == "E3" :
                occurences[2] += 1
            elif event == "E4" :
                occurences[3] += 1
            elif event == "E5" :
                occurences[4] += 1
            elif event == "E6" :
                occurences[5] += 1
        
        global times
        times = md.datestr2num(timestamps)
            
        event_occ = {}

        for t in times :
            if t in event_occ :
                event_occ[t] += 1
            else :
                event_occ[t] = 1
        dates = np.array(list(event_occ.keys()))
        occ = np.array(list(event_occ.values()))

        plt.clf()
        plt.plot(dates, occ)
        plt.show()
        plt.savefig('static/graph1')
        plt.clf()

        if notice == 0 and error == 0 :
            plt.axis('off')


            plt.savefig('static/graph2')
            plt.clf()
        else :
            perc = np.array([notice, error])
            perclab = ["notice", "error"]
            plt.pie(perc, labels=perclab)
            plt.savefig('static/graph2')
            plt.clf()

        x = np.array(["E1", "E2", "E3", "E4", "E5", "E6"])
        plt.bar(x, occurences, width=0.5)
        plt.savefig('static/graph3')      

    return render_template("graphs_plots.html")

# to create sorting and filtering feature
@app.route("/sort", methods=['POST'])
def sort():
    option = int(request.form.get('sort'))
    col = int(request.form.get('col'))
    order = int(request.form.get('order'))

    # sorting
    if option == 1 :
        # passing variables to bash script through a temporary file
        temp_s_path = os.path.join('temporary', 'temp_s.txt')
        with open(temp_s_path, "w") as file :
            file.write(f"col={col}\n")
            file.write(f"order={order}\n")

        copy_path = os.path.join('temporary', 'copy.csv')
        file_path = os.path.join('outputs', 'file.csv')

        # creating copy of file.csv
        with open(file_path, "r") as original :
            with open(copy_path, "w") as copy :
                for idx, line in enumerate(original) :
                    if idx == 0 :
                        copy.write(line)
                        continue
                    row = line.strip()
                    fields=row.split(',')
                    fields[1] = str(md.datestr2num(fields[1]))
                    modified_line = ",".join(fields) + "\n"
                    copy.write(modified_line)

        subprocess.run(
        ["bash", "sorted.sh"],
        )

        with open(copy_path, "r") as file :
            lines = file.readlines()

        # changing dates back to human readble format
        with open(copy_path, "w") as file :
            for idx, line in enumerate(lines) :
                if idx == 0 :
                    file.write(line)
                    continue
                rows = line.strip()
                fields = rows.split(",")
                fields[1] = (md.num2date(float(fields[1]))).strftime("%a %b %d %H:%M:%S %Y")
                modified_line = ",".join(fields) + "\n"
                file.write(modified_line)

        with open(copy_path, "r") as f :
            content=f.read()
        return render_template("csv_display.html", csv_content=content)

        
    else :
        # filter
        if order == 0 :
            level = "notice"
        elif order == 1 :
            level = "error"

        # passing the variables to bash script
        temp_level = os.path.join('temporary', 'temp_f.txt')
        with open(temp_level, "w") as file :
            file.write(f"level={level}\n")
        
        filter_copy_path = os.path.join('temporary', 'fcopy.csv')
        file_path = os.path.join('outputs', 'file.csv')

        with open(file_path, "r") as original :
            with open (filter_copy_path, "w") as copy :
                for line in original:
                    copy.write(line)

        subprocess.run(
        ["bash", "filter_table.sh"],
        )

        with open(filter_copy_path, "r") as f :
         content=f.read()
         return render_template("csv_display.html", csv_content=content)
    
# filtering the table based on event ID
@app.route("/filter_id", methods=['POST'])
def filter_id() :
    E1_response = request.form.get('E1')
    E2_response = request.form.get('E2')
    E3_response = request.form.get('E3')
    E4_response = request.form.get('E4')
    E5_response = request.form.get('E5')
    E6_response = request.form.get('E6') 
    
    temp_path = os.path.join('temporary', 'temp_e.txt')
    with open(temp_path, "w") as file :
        file.write(f"E1={E1_response}\n")
        file.write(f"E2={E2_response}\n")
        file.write(f"E3={E3_response}\n")
        file.write(f"E4={E4_response}\n")
        file.write(f"E5={E5_response}\n")
        file.write(f"E6={E6_response}\n")

    filter_copy_path = os.path.join('temporary', 'fcopy.csv')    
    file_path = os.path.join('outputs', 'file.csv')

    with open(file_path, "r") as original :
        with open (filter_copy_path, "w") as copy :
            for line in original:
                copy.write(line)

    subprocess.run(
    ["bash", "filter_table_id.sh"],
    )

    with open(filter_copy_path, "r") as f :
        content=f.read()
    return render_template("csv_display.html", csv_content=content)

# embedded python code editor
@app.route("/python", methods=['POST'])
def pyth() :
     
    user_code = request.form.get("python_code")
    plt.close('all')
    csv_full_path = os.path.join('outputs', 'file.csv')
    # trying if the python code is of valid syntax else throwing an exception
    try:
        # initializing variables for the user to operate on
        time_arr = []
        level_arr = []
        eventId_arr = []
        with open(csv_full_path,'r') as file:
            for index,line in enumerate(file):
                if index == 0:
                    continue
                line = line.strip()
                columns = line.split(",")
                time_arr.append(columns[1])
                level_arr.append(columns[2])
                eventId_arr.append(columns[3])

        time_array = np.array(time_arr)
        level_array = np.array(level_arr)
        eventId_array = np.array(eventId_arr)

        local = {
            "np":np,"plt":plt,"md":md,
            "time_array":time_array,"level_array":level_array,"eventId_array":eventId_array
        }
        plt.clf()
        plt.close('all')
        exec(user_code,{},local)
        
        # checking if the user has given data in pyplot
        if not plt.gca().has_data():
            raise ValueError("Please generate a plot.")
        
        plot_filename = os.path.join('static', 'user_graph.png')
        plt.savefig(plot_filename)
        plt.clf()
        plt.close('all')
        
        return render_template("graphs_plots.html",img_src=plot_filename,error="")

    except Exception as e:
        return render_template("graphs_plots.html",error=f"Error: {e}",img_src="")

# uploading an Android log
@app.route("/android_logs", methods=['POST'])
def android_upload() :
    uploaded_file = request.files['logfile']
    
    if uploaded_file.filename == '':
        return render_template('log_upload.html', msg="No file selected")
    
    log_file_path = os.path.join('uploads', 'file.log')
    uploaded_file.save(log_file_path)

    result = subprocess.run(
        ['bash', 'android_csv.sh', log_file_path],
        capture_output=True, text=True
    )
    
    if result.returncode == 2 :
        return render_template('log_upload.html', msg = "log file format incorrect")
    
    
     # saving the resultant .csv file in the outputs folder
    output_path = os.path.join(output_folder, "android.csv")

    # reading the .csv file to generate the table and pass it to webpage
    with open(output_path, "r") as f :
        content=f.read()
    return render_template("android_display.html", andr_csv_content=content)

# creating graphs for Android log
@app.route("/graphs_andr")
def graphs_andr() :
    
    # generating Components graph
    csv_path = os.path.join('outputs', 'android.csv')
    df = pd.read_csv(csv_path)
    df = df.dropna(subset=["Component"])
    component_counts = df["Component"].value_counts().to_dict()
    plt.clf()
    plt.bar(component_counts.keys(), component_counts.values(),width=0.5)
    plt.xticks([])
    plt.savefig('static/andr_g1.png')
    plt.clf()
    
    # generating traffic trend graph
    df = df.dropna(subset=["Tid"])
    traffic_counts = df.groupby("Time")["Tid"].sum().sort_index().to_dict()
    plt.clf()
    plt.plot(traffic_counts.keys(), traffic_counts.values())
    plt.xticks([])
    plt.savefig('static/andr_g2.png')
    plt.clf()
    
    # generating level graph
    df = df.dropna(subset=["Level"])
    level_counts = df["Level"].value_counts().to_dict()
    plt.clf()
    plt.pie(level_counts.values(), labels=level_counts.keys())
    plt.savefig('static/andr_g3.png')
    plt.clf()
    
    plt.close('all')  

    return render_template("andr_graphs.html")

# downloading first graph for android
@app.route("/graph1_downl")
def download_g1_andr () :
    img_path = os.path.join('static', 'andr_g1.png')
    output_path = os.path.join('outputs', 'android.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + "_component.png"
    return send_file(img_path,as_attachment=True, download_name=name)
    
# downloading second graph for android
@app.route("/graph2_downl")
def download_g2_andr () :
    img_path = os.path.join('static', 'andr_g2.png')
    output_path = os.path.join('outputs', 'android.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + "_traffic.png"
    return send_file(img_path,as_attachment=True, download_name=name)

# downloading third graph for android
@app.route("/graph3_downl")
def download_g3_andr () :
    img_path = os.path.join('static', 'andr_g3.png')
    output_path = os.path.join('outputs', 'android.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + "_level.png"
    return send_file(img_path,as_attachment=True, download_name=name)

# allowing user to upload sys logs
@app.route("/sys_log", methods=['POST'])
def sys_upload() :
    
    uploaded_file = request.files['logfile']
    
    if uploaded_file.filename == '':
        return render_template('log_upload.html', msg="No file selected")
    
    log_file_path = os.path.join('uploads', 'file.log')
    uploaded_file.save(log_file_path)

    result = subprocess.run(
        ['bash', 'sys.sh', log_file_path],
        capture_output=True, text=True
    )
    
    if result.returncode == 1 :
        return render_template('log_upload.html', msg = "log file format incorrect")
    
     # saving the resultant .csv file in the outputs folder
    output_path = os.path.join(output_folder, "sys.csv")

    # reading the .csv file to generate the table and pass it to webpage
    with open(output_path, "r") as f :
        content=f.read()
        
    return render_template("sys_display.html", sys_csv_content=content)

# generating sys graphs
@app.route("/graphs_sys")
def graphs_sys() :
    
    csv_path = os.path.join('outputs', 'sys.csv')
    df = pd.read_csv(csv_path)
    
    # generating time count graph
    df = df.dropna(subset=["Time"])
    time_counts = df["Time"].value_counts().to_dict()
    plt.clf()
    plt.plot(time_counts.keys(), time_counts.values())
    plt.xticks([])
    plt.savefig('static/sys_g1.png')
    plt.clf()
    
    # generating level count graph
    df = df.dropna(subset=["Level"])
    level_counts = df["Level"].value_counts().to_dict()
    plt.clf()
    plt.pie(level_counts.values(), labels=level_counts.keys())
    plt.savefig('static/sys_g2.png')
    plt.clf()
    
    # generating component count graph
    df = df.dropna(subset=["Component"])
    component_counts = df["Component"].value_counts().to_dict()
    plt.clf()
    plt.pie(component_counts.values(), labels=component_counts.keys())
    plt.savefig('static/sys_g3.png')
    plt.clf()
    
    plt.close('all')  

    return render_template("sys_graphs.html")

# downloading graph1 for sys logs
@app.route("/graph1_downl_sys")
def download_g1_sys () :
    img_path = os.path.join('static', 'sys_g1.png')
    output_path = os.path.join('outputs', 'sys.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + "_time.png"
    return send_file(img_path,as_attachment=True, download_name=name)
    
# downloading graph2 for sys logs
@app.route("/graph2_downl_sys")
def download_g2_sys () :
    img_path = os.path.join('static', 'sys_g2.png')
    output_path = os.path.join('outputs', 'sys.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + "_level.png"
    return send_file(img_path,as_attachment=True, download_name=name)

# downloading graph3 for sys logs
@app.route("/graph3_downl_sys")
def download_g3_sys () :
    img_path = os.path.join('static', 'sys_g3.png')
    output_path = os.path.join('outputs', 'sys.csv')
    andr_name, ext = os.path.split(output_path)
    name = andr_name + "_component.png"
    return send_file(img_path,as_attachment=True, download_name=name)

if __name__ == "__main__" :
    app.run(debug=True)