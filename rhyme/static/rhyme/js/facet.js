function rhymeStatsFacetModel(options) {
    var self = rhymeStatsModel(options);
    self.selector = ".chart-container";
    self.svg = d3.select(self.selector + " svg");

    self.facet = document.querySelector(self.selector).dataset.facet;
    self.icon = {
        'rating': 'star',
        'mood':  'heart',
        'energy': 'fire',
    }[self.facet]

    self.range = 5;    // number of bars
    self.xAxisMargin = 20;
    self.barMargin = 10;
    self.barTextOffset = 4;

    self.getSelectionFilter = function (selection) {
        return _.uniq(_.flatten(_.pluck(selection.data(), 'filter'))).join("&&");
    }

    self.draw = function (data) {
        self.drawBars(data);
        self.drawAxes(data);
    };

    self.setDimensions = function () {
        self.width = $(self.selector).width() || 1000;      // hack to force width, which is sometimes zero
        self.height = 250;
        self.svg.attr("width", self.width)
        self.svg.attr("height", self.height);
        self.barSize = self.width / self.range;
    };

    self.getXScale = function(data) {
        var scale = d3.scaleLinear().range([0, self.width]);
        scale.domain([0, self.range]);
        return scale;
    };

    self.getYScale = function(data) {
        var scale = d3.scaleLinear().range([self.height, 0]);
        scale.domain([0, d3.max(_.pluck(data, 'count'))])
        return scale;
    };

    self.drawAxes = function (data) {
        self.xAxis = d3.axisBottom(self.getXScale(data))
                       .scale(self.getXScale(data))
                       .tickFormat(function(y) { return parseInt(y + 1); })
                       .tickValues(_.map(_.range(0, self.range), function(y) { return y + .5; }));
        self.svg.append("g")
                .attr("class", "axis")
                .attr("transform", "translate(0," + (self.height - self.xAxisMargin) + ")")
                .call(self.xAxis);
        self.svg.selectAll(".axis text").attr("y", 10);
    }

    self.drawBars = function (data) {
        let bars = self.svg.selectAll("g")
                                    .data(data)
                                    .enter().append("g")
                                    .attr("transform", function(d, i) { return "translate(" + i * self.barSize + ", 0)"; });
        let yScale = self.getYScale(data);
        bars.append("rect")
                .attr("y", function(d) { return yScale(d.count); })
                .attr("width", self.barSize - self.barMargin)
                .attr("height", function(d) { return self.height - yScale(d.count); });
    }

    self.reformatData = function(data) {
        let dataAsList = [];
        _.each(_.range(1, 6), function (value) {
            const count = data.stats[value];
            dataAsList.push({
                value: value,
                filter: self.facet + '=' + value,
                count: count,
                description: count + " " + _.map(_.range(value), x => "<span class='fas fa-" + self.icon + "'></span>").join(""),
            });
        });
        return dataAsList;
    }

    self.refresh();

    return self;
}

$(function() {
    var model = rhymeStatsFacetModel({
        model: 'song',
        url: reverse('facet_json') + '?facet=' + self.facet,
    });
    ko.applyBindings(model);
});
