module.exports = function createReportController({ reportService }) {
    return {
        async financialReport(req, res) {
            const report = await reportService.getFinancialReport();
            res.status(200).json(report);
        },
    };
};
