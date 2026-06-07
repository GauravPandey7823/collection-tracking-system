const services = {

    1: [
        {id:1, name:"Technology Consulting"},
        {id:2, name:"Architecture Review"},
        {id:3, name:"Project Planning"},
        {id:4, name:"Corporate Training"},
        {id:5, name:"AI Consulting"},
        {id:6, name:"Cloud Consulting"},
        {id:7, name:"Database Consulting"}
    ],

    2: [
        {id:101, name:"Website Development"},
        {id:102, name:"Web Application Development"},
        {id:103, name:"Mobile Application Development"},
        {id:104, name:"Python Development"},
        {id:105, name:"Django Development"},
        {id:106, name:"Java Development"},
        {id:107, name:"AI Application Development"},
        {id:108, name:"Data Science Solutions"},
        {id:109, name:"API Development"}
    ]
};

document.getElementById("department").addEventListener("change", function() {

    let dept = this.value;
    let serviceDropdown = document.getElementById("service");

    serviceDropdown.innerHTML =
        '<option value="">Select Service</option>';

    if (services[dept]) {

        services[dept].forEach(function(service) {

            serviceDropdown.innerHTML +=
                `<option value="${service.id}">
                    ${service.name}
                </option>`;

        });

    }

});