(function () {
    var stateSelect = document.getElementById("state-filter");
    var countySelect = document.getElementById("county-filter");
    var startDate = document.getElementById("start-date");
    var endDate = document.getElementById("end-date");
    var applyBtn = document.getElementById("apply-filters");
    var infoBox = document.getElementById("explorer-info");
    var warningBox = document.getElementById("explorer-warning");
    var loading = document.getElementById("loading");
    var homeSection = document.getElementById("home-chart-section");
    var rentSection = document.getElementById("rent-chart-section");
    var noRentalMsg = document.getElementById("no-rental-data");

    function getSelectedValues(selectEl) {
        var values = [];
        for (var i = 0; i < selectEl.options.length; i++) {
            if (selectEl.options[i].selected) {
                values.push(selectEl.options[i].value);
            }
        }
        return values;
    }

    function buildQuery(key, values) {
        return values.map(function (v) {
            return encodeURIComponent(key) + "=" + encodeURIComponent(v);
        }).join("&");
    }

    // When states change, fetch counties
    stateSelect.addEventListener("change", function () {
        var states = getSelectedValues(stateSelect);
        var url = "/explorer/api/counties";
        if (states.length > 0) {
            url += "?" + buildQuery("states", states);
        }
        fetch(url)
            .then(function (resp) { return resp.json(); })
            .then(function (counties) {
                countySelect.innerHTML = "";
                counties.forEach(function (c) {
                    var opt = document.createElement("option");
                    opt.value = c;
                    opt.textContent = c;
                    countySelect.appendChild(opt);
                });
            });
    });

    // Apply filters
    applyBtn.addEventListener("click", function () {
        var states = getSelectedValues(stateSelect);
        var counties = getSelectedValues(countySelect);

        if (states.length === 0 && counties.length === 0) {
            infoBox.style.display = "block";
            infoBox.textContent = "Please select at least one state or county.";
            return;
        }

        infoBox.style.display = "none";
        warningBox.style.display = "none";
        homeSection.style.display = "none";
        rentSection.style.display = "none";
        noRentalMsg.style.display = "none";
        loading.classList.add("active");

        var params = [];
        if (states.length > 0) params.push(buildQuery("states", states));
        if (counties.length > 0) params.push(buildQuery("counties", counties));
        if (startDate.value) params.push("start=" + encodeURIComponent(startDate.value));
        if (endDate.value) params.push("end=" + encodeURIComponent(endDate.value));

        fetch("/explorer/api/chart-data?" + params.join("&"))
            .then(function (resp) { return resp.json(); })
            .then(function (data) {
                loading.classList.remove("active");

                if (data.error) {
                    warningBox.textContent = data.error;
                    warningBox.style.display = "block";
                    return;
                }

                if (data.home_chart) {
                    var layout = { responsive: true, margin: { t: 30, r: 20, b: 40, l: 60 } };
                    Plotly.newPlot("home-chart", data.home_chart.data,
                        Object.assign({}, data.home_chart.layout, layout));
                    homeSection.style.display = "block";
                }

                if (data.rent_chart) {
                    var layout2 = { responsive: true, margin: { t: 30, r: 20, b: 40, l: 60 } };
                    Plotly.newPlot("rent-chart", data.rent_chart.data,
                        Object.assign({}, data.rent_chart.layout, layout2));
                    rentSection.style.display = "block";
                } else {
                    noRentalMsg.style.display = "block";
                }
            })
            .catch(function () {
                loading.classList.remove("active");
                warningBox.textContent = "An error occurred loading the data. Please try again.";
                warningBox.style.display = "block";
            });
    });
})();
