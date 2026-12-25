module.exports = function createCheckoutController({ checkoutService, authService }) {
    return {
        async checkout(req, res) {
            const { usr: userName, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body;
            if (!userName || !email || !courseId || !cardNumber) {
                return res.status(400).send('Bad Request');
            }
            if (!authService.isWellTypedPasswordInput(password)) {
                return res.status(400).send('Bad Request');
            }

            const result = await checkoutService.checkout({ userName, email, password, courseId, cardNumber });
            res.status(200).json({ msg: 'Sucesso', enrollment_id: result.enrollmentId });
        },
    };
};
