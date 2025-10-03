function showEditor() {
    document.getElementById('pythoncode').style.display = 'block';
}

window.onload = function(){
    let err = "{{ error }}";
    let src = "{{ img_src }}";

    if (err){
        document.getElementById("error").innerText = err;
        document.getElementById("user_error").style.display = "block";
        document.getElementById("user_graph").style.display = "none";
    } else if (src){
        document.getElementById("user_graph").innerHTML = `<img src="${src}">`;
        document.getElementById("user_error").style.display = "none";
        document.getElementById("user_graph").style.display = "block";
        }
}
