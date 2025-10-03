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
        for (let j = 0; j < 8; j++)
        {
            if (i == 0)
            {
                tag = "th"

                if(j == 7)
                {
                    for(k = 8; k < rows[i].length; k++)
                    {
                        rows[i][7] += rows[i][k]
                    }
                }

            }
            else
            {
                tag = "td";
            }
            table += `<${tag}>${rows[i][j].trim()}</${tag}>`;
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