function make_table(x)
{
    const rows = [];
    const lines = x.trim().split("\n");
    for (let i = 0; i < lines.length; i++)
    {
        rows.push(lines[i].split(","));
    }

    let table = "<table border='2'>";

    for (let i = 0; i < rows.length; i++)
    {
        table += "<tr>";
        for (let j = 0; j < rows[i].length; j++)
        {
            if (i == 0)
            {
                if (j == 0) 
                {
                    tag = "th";
                    table += "<th onclick=\"toggleDropdown('1')\">"
                    table += "<span class=\"header\">LineId</span>"
                    table += "<div id='1' class=\"dropdown-content\">"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 1, 1)\">Sort in ascending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 1, 0)\">Sort in descending order</div><br>"
                    table += "</div>"
                    table += "</th>"
                }
                else if (j == 1)
                {
                    tag = "th";
                    table += "<th onclick=\"toggleDropdown('2')\">"
                    table += "<span class=\"header\">Time</span>"
                    table += "<div id='2' class=\"dropdown-content\">"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 2, 1)\">Sort in ascending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 2, 0)\">Sort in descending order</div><br>"
                    table += "</div>"
                    table += "</th>"
                }
                else if (j == 2) 
                {
                    tag = "th";
                    table += "<th onclick=\"toggleDropdown('3')\">"
                    table += "<span class=\"header\">Level</span>"
                    table += "<div id='3' class=\"dropdown-content\">"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 3, 1)\">Sort in ascending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 3, 0)\">Sort in descending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 0, 3, 0)\">Filter notice</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 0, 3, 1)\">Filter error</div><br>"
                    table += "</div>"
                    table += "</th>"
                }
                else if (j == 3)
                {
                    tag = "th";
                    table += "<th onclick=\"toggleDropdown('4')\">"
                    table += "<span class=\"header\">Content</span>"
                    table += "<div id='4' class=\"dropdown-content\">"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 4, 1)\">Sort in ascending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 4, 0)\">Sort in descending order</div><br>"
                    table += "</div>"
                    table += "</th>"
                }
                else if (j == 4)
                {
                    tag = "th";
                    table += "<th onclick=\"toggleDropdown('5')\">"
                    table += "<span class=\"header\">EventId</span>"
                    table += "<div id='5' class=\"dropdown-content\">"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 5, 1)\">Sort in ascending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"submitDropdown(event, 1, 5, 0)\">Sort in descending order</div><br>"
                    table += "<div class=\"download-option\" onclick=\"showFilter()\">Filter</div><br>"
                    table += "</div>"
                    table += "</th>"
                }
                else if (j == 5)
                {
                    tag = "th";
                    table += "<th>"
                    table += "<span class=\"header\">Template</span>"
                    table += "</th>"
                }

            }
            else
            {
                tag = "td";
                table += `<${tag}>${rows[i][j].trim()}</${tag}>`;
            }
        }
        table += "</tr>";
    }

    table += "</table>";

    return table;
}

document.addEventListener("DOMContentLoaded", () => {
    const table = make_table(csv_data);
    document.getElementById("table").innerHTML = table;
});

function showForm ()
{
    var parameter = document.getElementById('filter-parameter').value;
    document.getElementById('level_form').style.display = 'none';
    document.getElementById('eventid_form').style.display = 'none';

    if (parameter == "level")
    {
        document.getElementById('level_form').style.display = 'block';
    }
    else 
    {
        document.getElementById('eventid_form').style.display = 'block';
    }
}

function toggleDropdown(id) {
    document.querySelectorAll('.dropdown-content').forEach(el => {
        if (el.id === id) {
          el.style.display = el.style.display === 'block' ? 'none' : 'block';
        } else {
          el.style.display = 'none';
        }
      });
}

    window.onclick = function(e) {
        if (!e.target.closest("th")) {
          document.querySelectorAll(".dropdown-content").forEach(el => el.style.display = "none");
        }
    };

    function submitDropdown(event, sort, col, order) {
        event.stopPropagation();  // <--- Prevent toggleDropdown from being triggered
        document.getElementById("formSort").value = sort;
        document.getElementById("formCol").value = col;
        document.getElementById("formOrder").value = order;
        document.getElementById("dropdownForm").submit();
      }

function showFilter() {
    document.getElementById("eventid_form").style.display = "block";
}