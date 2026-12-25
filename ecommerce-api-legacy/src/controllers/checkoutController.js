const { parseCheckout } = require('./validators');

module.exports = function createCheckoutController({ checkoutService }) {
    return {
        async checkout(req, res) {
            const result = await checkoutService.checkout(parseCheckout(req.body));
            res.status(200).json({ msg: 'Sucesso', enrollment_id: result.enrollmentId });
        },
    };
};
