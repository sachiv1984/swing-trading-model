import PropTypes from "prop-types";
import { Plus } from "lucide-react";
import { Button } from "../ui/button";

export default function AddTickerButton({ onClick }) {
  return (
    <Button
      onClick={onClick}
    >
      <Plus className="w-4 h-4 mr-2" />
      Add Ticker
    </Button>
  );
}

AddTickerButton.propTypes = {
  onClick: PropTypes.func.isRequired,
};
