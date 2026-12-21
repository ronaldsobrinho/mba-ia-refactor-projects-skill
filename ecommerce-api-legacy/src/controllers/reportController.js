function createReportController({ reportService }) {
    return async function getFinancialReport(req, res) {
        const report = await reportService.buildFinancialReport();
        res.json(report);
    };
}

module.exports = { createReportController };
